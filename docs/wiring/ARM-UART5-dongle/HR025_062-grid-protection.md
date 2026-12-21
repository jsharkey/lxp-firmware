# HR 25-62 — grid-code protection + reactive

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

Large block (set per grid code). Groups:

- **25-28** GridVolt/FreqConnLow/High — allowed grid connection V/F range.
- **29-41** GridVoltLimit1/2/3 Low/High + times, GridVoltMovAvgHigh — over/under-
  voltage protection points & times (levels 1-3).
- **42-53** GridFreqLimit1/2/3 Low/High + times — over/under-frequency protection.
- **54-58** MaxQPercentForQV, V1L/V2L/V1H/V2H — Q(V) curve points.
- **59** ReactivePowerCMDType (0-7), **60** ActivePowerPercentCMD (%),
  **61** ReactivePowerPercentCMD (%), **62** PFCMD (0.001).

Units/ranges "according to grid regulation"; see spec pages 15-17 for each.

## Side-effects of writing

**Grid-protection & reactive-power configuration for the DSP.** These define the
protection curves the real-time power FSM enforces, so they are persisted to
config flash and pushed to the DSP in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md)).
The ARM stores/forwards them; the DSP acts on them. Related reactive-curve
lock-in/out params are HR 92-97 (index-only). **Open:** per-field offsets in the
DSP config block (the field-level map in [`docs/10`](../../10-dsp-config-field-map.md)
is still being completed).

> **Correction (ceaa-07xx trace):** six registers in this block have **no RAM
> behind them** on the 07 image and serve constant 0: **HR 41**
> (GridVoltMovAvgHigh) and **HR 54-58** (MaxQPercentForQV, V1L, V2L, V1H, V2H —
> the Q(V) curve points). The writer has no case for them either. Everything else
> (HR 25-40, 42-53, 59-62) is real RAM in the block `0x2000cd5c..0x2000cd9f`.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

None of these registers is on the factory 12000XP HMI: no Settings or Data field,
no label string, and no HMI function reads the RAM. Nor are they in the 12000XP manual:
the LCD §14 and Monitor Center §16 (pp.65-72) have no grid-protection,
connect-range, Q(V) or PF setting. The only related 12000XP manual text is the fault list's
"AC voltage out of range" / "AC frequency out of range" (p.75), which is a
consequence of these limits, not their definition. So **nothing here is traced**.
Name and unit come from the Modbus PDF (p.15-17). Where the factory writer's bounds or
defaults only make sense at the Modbus PDF scale, scale/range is rated *medium*
(firmware + Modbus PDF). The 18kPV is different: its LCD shows the trip table and
the 18kPV manual pictures it (see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 25 | GridVoltConnLow | grid-connect voltage range, low | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.40 "Grid Volt Connect Low(V)"; was medium: firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center Overview p.22, p.40 "Grid Volt Connect Low(V)"; was medium: firmware trace + Modbus PDF: `0x20008946`, writes 0-2299 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.45 Rule 21 enter service `Applicable voltage low` 91.7 %Vnom (fixed), the same connect-window low limit; Lux states it in %Vnom, the firmware in 0.1 V (91.7 % of 240 V = 220.1 V, inside the accepted range); the emulated 1920 default is a 50 Hz profile, not a contradiction) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was high (Monitor Center Overview p.22, p.40 "Grid Volt Connect Low(V)"; was medium: firmware bounds + Modbus PDF: writes accept 0-229.9 V (0.1 V), below the 230 V nominal, as a connect low limit (`tools/write6k.py`); served from u16 `0x200068e8` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 26 | GridVoltConnHigh | grid-connect voltage range, high | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.40 "Grid Volt Connect High(V)"; was medium: firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center Overview p.22, p.40 "Grid Volt Connect High(V)"; was medium: firmware trace + Modbus PDF: `0x20008944`, writes 2301-3200 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.45 Rule 21 enter service `Applicable voltage high` 105 %Vnom, adjustable 105-106 %Vnom, the same connect-window high limit; Lux states it in %Vnom, the firmware in 0.1 V (252.0-254.4 V at 240 V, inside the accepted range); the emulated 2600 default is a 50 Hz profile, not a contradiction) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was high (Monitor Center Overview p.22, p.40 "Grid Volt Connect High(V)"; was medium: firmware bounds + Modbus PDF: writes accept 230.1-299.9 V (0.1 V), above the nominal, as a connect high limit (`tools/write6k.py`); served from u16 `0x200068e6` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 27 | GridFreqConnLow | grid-connect frequency range, low | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.41 "Grid Freq Connect Low(Hz)"; was medium: firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center Overview p.22, p.41 "Grid Freq Connect Low(Hz)"; was medium: firmware trace + Modbus PDF: `0x2000894a`, writes 4500-5999 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.45 Rule 21 enter service `Applicable frequency low` in Hz, default 59.5, adjustable 59.0-59.9, inside the accepted range; EG4's 20xx V0C loads 59.50 and Lux V0B 59.00 in one profile, docs/54 §8b; the emulated 4750 default is a 50 Hz profile, not a contradiction) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was high (Monitor Center Overview p.22, p.41 "Grid Freq Connect Low(Hz)"; was medium: firmware bounds + Modbus PDF: writes accept 45.01-59.99 Hz (0.01 Hz), a connect low limit (`tools/write6k.py`); served from u16 `0x200068ec` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 28 | GridFreqConnHigh | grid-connect frequency range, high | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.40 "Grid Freq Connect High(Hz)"; was medium: firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center Overview p.22, p.40 "Grid Freq Connect High(Hz)"; was medium: firmware trace + Modbus PDF: `0x20008948`, writes 5001-6700 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.45 Rule 21 enter service `Applicable frequency high` in Hz, default 60.1, adjustable 60.1-61.0, inside the accepted range; EG4's 20xx V0C loads 60.10 and Lux V0B 61.00 in one profile, docs/54 §8b; the emulated 5150 default is a 50 Hz profile, not a contradiction) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was high (Monitor Center Overview p.22, p.40 "Grid Freq Connect High(Hz)"; was medium: firmware bounds + Modbus PDF: writes accept 50.01-64.99 Hz (0.01 Hz), a connect high limit (`tools/write6k.py`); served from u16 `0x200068ea` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 29 | GridVoltLimit1Low | grid UV level 1 trip point | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `LV1` threshold, 0.1 V, s16 3.1 + 18kPV manual p.50 Advanced figure `LV1` with unit `V` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 0-229.9 V (0.1 V), an under-voltage trip point (`tools/write6k.py`); served from u16 `0x200068bc` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 30 | GridVoltLimit1High | grid OV level 1 trip point | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `HV1` threshold, 0.1 V, s16 3.1 + 18kPV manual p.50 Advanced figure `HV1` with unit `V` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 230.1-299.9 V (0.1 V), an over-voltage trip point (`tools/write6k.py`); served from u16 `0x200068b6` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 31 | GridVoltLimit1LowTime | grid UV level 1 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `LV1` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `LV1` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068c8` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 32 | GridVoltLimit1HighTime | grid OV level 1 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `HV1` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `HV1` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068c2` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 33 | GridVoltLimit2Low | grid UV level 2 trip point | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `LV2` threshold, 0.1 V, s16 3.1 + 18kPV manual p.50 Advanced figure `LV2` with unit `V` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 0-229.9 V (0.1 V), an under-voltage trip point (`tools/write6k.py`); served from u16 `0x200068be` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 34 | GridVoltLimit2High | grid OV level 2 trip point | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `HV2` threshold, 0.1 V, s16 3.1 + 18kPV manual p.50 Advanced figure `HV2` with unit `V` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 230.1-299.9 V (0.1 V), an over-voltage trip point (`tools/write6k.py`); served from u16 `0x200068b8` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 35 | GridVoltLimit2LowTime | grid UV level 2 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `LV2` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `LV2` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068ca` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 36 | GridVoltLimit2HighTime | grid OV level 2 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `HV2` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `HV2` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068c4` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 37 | GridVoltLimit3Low | grid UV level 3 trip point | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `LV3` threshold, 0.1 V, s16 3.1 + 18kPV manual p.50 Advanced figure `LV3` with unit `V` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 0-229.9 V (0.1 V), an under-voltage trip point (`tools/write6k.py`); served from u16 `0x200068c0` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 38 | GridVoltLimit3High | grid OV level 3 trip point | V | 0.1 | 1 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `HV3` threshold, 0.1 V, s16 3.1 + 18kPV manual p.50 Advanced figure `HV3` with unit `V` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 230.1-299.9 V (0.1 V), an over-voltage trip point (`tools/write6k.py`); served from u16 `0x200068ba` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 39 | GridVoltLimit3LowTime | grid UV level 3 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `LV3` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `LV3` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068cc` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 40 | GridVoltLimit3HighTime | grid OV level 3 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `HV3` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `HV3` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068c6` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 41 | GridVoltMovAvgHigh | sliding-average OV point | V | 0.1 | 1 | no | n/a (not served: constant 0; Modbus PDF only) | no | high (Monitor Center: 18kPV manual v2.4.2 p.50 web setting `Grid Volt Mov Avg High(V)` (Installer Settings, a Monitor Center chapter); was medium: firmware trace + Modbus PDF: `0x20008942`, writes 2301-3200 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 42 | GridFreqLimit1Low | grid UF level 1 trip point | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `LF1` threshold, 0.01 Hz, s16 2.2 + 18kPV manual p.50 Advanced figure `LF1` with unit `Hz` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 45.01-59.99 Hz (0.01 Hz), an under-frequency trip point (`tools/write6k.py`); served from u16 `0x200068d4` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 43 | GridFreqLimit1High | grid OF level 1 trip point | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `HF1` threshold, 0.01 Hz, s16 2.2 + 18kPV manual p.50 Advanced figure `HF1` with unit `Hz` + Modbus PDF) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 50.01-64.99 Hz (0.01 Hz), an over-frequency trip point (`tools/write6k.py`); served from u16 `0x200068ce` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 44 | GridFreqLimit1LowTime | grid UF level 1 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `LF1` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `LF1` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068e0` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 45 | GridFreqLimit1HighTime | grid OF level 1 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `HF1` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `HF1` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068da` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 46 | GridFreqLimit2Low | grid UF level 2 trip point | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `LF2` threshold, 0.01 Hz, s16 2.2 + 18kPV manual p.50 Advanced figure `LF2` with unit `Hz` + Modbus PDF) | no | medium (firmware bounds + Modbus PDF: writes accept 45.01-59.99 Hz (0.01 Hz), an under-frequency trip point (`tools/write6k.py`); served from u16 `0x200068d6` raw; 6000XP manual silent) | HMI trace | — | — | — |
| HR 47 | GridFreqLimit2High | grid OF level 2 trip point | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `HF2` threshold, 0.01 Hz, s16 2.2 + 18kPV manual p.50 Advanced figure `HF2` with unit `Hz` + Modbus PDF) | no | medium (firmware bounds + Modbus PDF: writes accept 50.01-64.99 Hz (0.01 Hz), an over-frequency trip point (`tools/write6k.py`); served from u16 `0x200068d0` raw; 6000XP manual silent) | HMI trace | — | — | — |
| HR 48 | GridFreqLimit2LowTime | grid UF level 2 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `LF2` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `LF2` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068e2` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 49 | GridFreqLimit2HighTime | grid OF level 2 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `HF2` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `HF2` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, block filler, getter, writer; pushed in DSP blocks 8/10, which the CCAA-xxxx12 DSP config parser discards (receive-side proof, see 6000XP DSP trace); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068dc` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 50 | GridFreqLimit3Low | grid UF level 3 trip point | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `LF3` threshold, 0.01 Hz, s16 2.2 + 18kPV manual p.50 Advanced figure `LF3` with unit `Hz` + Modbus PDF) | no | medium (firmware bounds + Modbus PDF: writes accept 45.01-59.99 Hz (0.01 Hz), an under-frequency trip point (`tools/write6k.py`); served from u16 `0x200068d8` raw; 6000XP manual silent) | HMI trace | — | — | — |
| HR 51 | GridFreqLimit3High | grid OF level 3 trip point | Hz | 0.01 | 2 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | yes | very high (LCD Advanced › grid table `HF3` threshold, 0.01 Hz, s16 2.2 + 18kPV manual p.50 Advanced figure `HF3` with unit `Hz` + Modbus PDF) | no | medium (firmware bounds + Modbus PDF: writes accept 50.01-64.99 Hz (0.01 Hz), an over-frequency trip point (`tools/write6k.py`); served from u16 `0x200068d2` raw; 6000XP manual silent) | HMI trace | — | — | — |
| HR 52 | GridFreqLimit3LowTime | grid UF level 3 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `LF3` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `LF3` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068e4` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 53 | GridFreqLimit3HighTime | grid OF level 3 trip time | main period (Modbus PDF); 18kPV: s at 0.01 | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: "main period" unit unproven; no HMI field)) | yes | very high (LCD Advanced › grid table `HF3` time, u16 3.2 `S` = **0.01 s** + 18kPV manual p.50 Advanced figure `HF3` time box with unit `S` + Modbus PDF meaning; the Modbus PDF's "main period" unit is superseded on 18kPV by the rendering, see 18kPV) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200068de` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | HMI trace | — | — | — |
| HR 54 | MaxQPercentForQV | Q(V) max reactive power | % | 1 | 0 | no | n/a (not served: constant 0; Modbus PDF only) | no | medium (firmware trace + Modbus PDF: `0x2000895c`, writes 0-80 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 55 | V1L | Q(V) curve undervoltage 1 | V | 0.1 | 1 | no | n/a (not served: constant 0; Modbus PDF only) | no | medium (firmware trace + Modbus PDF: `0x20008952`, writes 0-65535 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 56 | V2L | Q(V) curve undervoltage 2 | V | 0.1 | 1 | no | n/a (not served: constant 0; Modbus PDF only) | no | medium (firmware trace + Modbus PDF: `0x20008954`, writes 0-2299 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 57 | V1H | Q(V) curve overvoltage 1 | V | 0.1 | 1 | no | n/a (not served: constant 0; Modbus PDF only) | no | medium (firmware trace + Modbus PDF: `0x20008956`, writes 0-3200 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 58 | V2H | Q(V) curve overvoltage 2 | V | 0.1 | 1 | no | n/a (not served: constant 0; Modbus PDF only) | no | medium (firmware trace + Modbus PDF: `0x20008958`, writes 2301-3200 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 59 | ReactivePowerCMDType | reactive-power command mode | enum | — | — | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (0-6: firmware window + Modbus PDF; value 7 is listed by the Modbus PDF but refused by the factory, so unsupported on this image)) | no | high (Monitor Center: 18kPV manual v2.4.2 p.49 web setting `Reactive Power Type` (Installer Settings, a Monitor Center chapter); was medium: firmware trace + Modbus PDF: `0x20008905`, writes 0-7 with the defaults loaded; no LCD field, 18kPV manual silent) | no | n/a (unused: ARM readers only defaults, sanitizer, flash load, getter, writer and the block-8 staging/filler; block 8 `0x16`, which DSP `CCAA-xxxx12` drops (no block-8 case); ccaa-xx12xx; on ccaa-xx15xx + CCAA-xxxx15 the block is parsed into `0x9b08`, which nothing reads (parsed-but-never-read proof, accepted); was medium (firmware bounds + Modbus PDF: writes accept 0-6, a small mode enum (as on the 12000XP) (`tools/write6k.py`); served from byte `0x200068b3` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 60 | ActivePowerPercentCMD | active-power limit | % | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.41 "Active Power Percent(%)", the maximum output power; was medium: firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center Overview p.22, p.41 "Active Power Percent(%)", with an 18kPV example (100 % = 12 kW output); was medium: firmware trace + Modbus PDF: `0x20008906`, writes 0-100 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.50 Rule 21 active power limit mode `Maximum Active Power(%)`, default 100, 0-100: agrees on name, unit, range and default) | no | n/a (unused: ARM readers only defaults, sanitizer, flash load, getter, writer and the block-8 staging/filler; block 8 `0x18`, which DSP `CCAA-xxxx12` drops (no block-8 case); ccaa-xx12xx; on ccaa-xx15xx + CCAA-xxxx15 the block is parsed into `0x9b08`, which nothing reads (parsed-but-never-read proof, accepted); was high (Monitor Center Overview p.22, p.41 "Active Power Percent(%)"; was medium: firmware bounds + Modbus PDF: writes accept 0-100 % (`tools/write6k.py`); served from byte `0x200068ac` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 61 | ReactivePowerPercentCMD | reactive-power setpoint | % | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center: 18kPV manual v2.4.2 p.49 web setting `Reactive Power Percent (%)` (Installer Settings, a Monitor Center chapter); was medium: firmware trace + Modbus PDF: `0x20008907`, writes 0-80 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.48 Rule 21 constant reactive power mode `Constant Reactive Power` as % of nameplate apparent power, default 44, 0-60: agrees on meaning and unit; Lux's 0-60 lies inside the firmware's 0-80; under-/over-excited is a separate choice in Lux) | no | n/a (unused: ARM readers only defaults, sanitizer, flash load, getter, writer and the block-8 staging/filler; block 8 `0x17`, which DSP `CCAA-xxxx12` drops (no block-8 case); ccaa-xx12xx; on ccaa-xx15xx + CCAA-xxxx15 the block is parsed into `0x9b08`, which nothing reads (parsed-but-never-read proof, accepted); was medium (firmware bounds + Modbus PDF: writes accept 0-60 % (`tools/write6k.py`); served from byte `0x200068ad` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 62 | PFCMD | power-factor setpoint | — (PF) | 0.001 | 3 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (firmware bounds + Modbus PDF; no HMI field, 12000XP manual silent)) | no | high (Monitor Center: 18kPV manual v2.4.2 p.49 web setting `PF CMD` (Installer Settings, a Monitor Center chapter); was medium: firmware trace + Modbus PDF: `0x2000894e`, writes 750-1000 with the defaults loaded; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.46 Rule 21 specified power factor `Constant Power Factor`, default 1, 0.8-1: agrees on meaning and default (1000 = 1.000); Lux's floor 0.8 vs the firmware's 0.750, noted; under-/over-excited is a separate choice in Lux) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer and the block-8 filler; block 8 `0x1d`/`0x1e`, which DSP `CCAA-xxxx12` drops (no block-8 case); ccaa-xx12xx; CCAA-xxxx15's block-8 case stops at `0x1c`, so it never reads them (parsed-but-never-read proof, accepted); was medium (firmware bounds + Modbus PDF: writes accept 750-1000 and 1750-2000, a power factor of 0.750-1.000 either way (the second band read as the other sign, inferred) (`tools/write6k.py`); served from u16 `0x200068ee` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

HR 41 and HR 54-58 **read constant 0 on ceaa-07xx** (not served, `reads=[]`).

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 25 GridVoltConnLow | Modbus PDF p.15 | `GridVoltConnLow` | low end of the allowed grid-connect voltage, 0.1 V, set by the grid regulation |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable voltage low` | Rule 21 enter-service limit, fixed at 91.7 %Vnom |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings, a Monitor Center chapter) | `Grid Volt Connect Low (V)` | one of the four limits the grid must be inside before the inverter connects |
|  | Monitor Center Overview p.22, p.40 | `Grid Volt Connect Low(V)` | the grid-connect voltage range; p.40: from 0 up to the nominal, which follows the grid-voltage setting (208 or 240 V) |
| HR 26 GridVoltConnHigh | Modbus PDF p.15 | `GridVoltConnHigh` | high end of the allowed grid-connect voltage, 0.1 V |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable voltage high` | default 105 %Vnom, adjustable 105-106 %Vnom |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Volt Connect High (V)` | as for the low limit |
|  | Monitor Center Overview p.22, p.40 | `Grid Volt Connect High(V)` | the grid-connect voltage range; p.40: from the nominal up to 320 |
| HR 27 GridFreqConnLow | Modbus PDF p.15 | `GridFreqConnLow` | low end of the grid-connect range, 0.01 Hz (its text says voltage range) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable frequency low` | default 59.5 Hz, adjustable 59.0-59.9 Hz |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Freq Connect Low (Hz)` | as for the voltage limits |
|  | Monitor Center Overview p.22, p.41 | `Grid Freq Connect Low(Hz)` | the grid-connect frequency range; p.41: from 45 up to the nominal (50 or 60 Hz) |
| HR 28 GridFreqConnHigh | Modbus PDF p.15 | `GridFreqConnHigh` | high end of the grid-connect range, 0.01 Hz (its text says voltage range) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable frequency high` | default 60.1 Hz, adjustable 60.1-61.0 Hz |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Freq Connect High (Hz)` | as for the voltage limits |
|  | Monitor Center Overview p.22, p.40 | `Grid Freq Connect High(Hz)` | p.22: the grid-connect frequency range; p.40 repeats the voltage line instead (a voltage range from nominal to 320) |
| HR 29/33/37 GridVoltLimit1/2/3Low | Modbus PDF p.15-16 | `GridVoltLimit1Low` / `GridVoltLimit2Low` / `GridVoltLimit3Low` | level 1/2/3 undervoltage protection point, 0.1 V |
|  | 18kPV LCD | `LV1` / `LV2` / `LV3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.1 V, `V` |
|  | 18kPV manual p.50 | `LV1` / `LV2` / `LV3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `Low Voltage (LV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 Low(V)` (LV1), `Grid Volt Limit2 Low(V)` (LV2) | UL 1741 SA trip table: LV1 default 88 %Vnom (0-88), LV2 50 %Vnom (0-50); no level 3 |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Volt Limit 1-3 Low (V)` | the lowest grid voltage the inverter accepts |
| HR 30/34/38 GridVoltLimit1/2/3High | Modbus PDF p.15-16 | `GridVoltLimit1High` / `GridVoltLimit2High` / `GridVoltLimit3High` | level 1/2/3 overvoltage protection point, 0.1 V |
|  | 18kPV LCD | `HV1` / `HV2` / `HV3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.1 V, `V` |
|  | 18kPV manual p.50 | `HV1` / `HV2` / `HV3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `High Voltage (HV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 High(V)` (HV1), `Grid Volt Limit2 High(V)` (HV2) | HV1 default 110 %Vnom (110-120), HV2 fixed 120 %Vnom; no level 3 |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Volt Limit 1-3 High (V)` | the highest grid voltage the inverter accepts |
| HR 31/35/39 GridVoltLimit1/2/3LowTime | Modbus PDF p.15-16 | `GridVoltLimit1LowTime` / `GridVoltLimit2LowTime` / `GridVoltLimit3LowTime` | level 1/2/3 undervoltage protection time, in an undefined "main period" |
|  | 18kPV LCD | `LV1` / `LV2` / `LV3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `LV1` / `LV2` / `LV3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `Low Voltage (LV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 Low Time`, `Grid Volt Limit2 Low Time` | LV1 default 21 s (2-50 s), LV2 2 s (160 ms-21 s); a note says times are entered as a count of grid cycles; no level 3 |
| HR 32/36/40 GridVoltLimit1/2/3HighTime | Modbus PDF p.15-16 | `GridVoltLimit1HighTime` / `GridVoltLimit2HighTime` / `GridVoltLimit3HighTime` | level 1/2/3 overvoltage protection time, in an undefined "main period" |
|  | 18kPV LCD | `HV1` / `HV2` / `HV3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `HV1` / `HV2` / `HV3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `High Voltage (HV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 High Time`, `Grid Volt Limit2 High Time` | HV1 default 13 s (1-13 s), HV2 fixed 160 ms; same cycles note; no level 3 |
| HR 41 GridVoltMovAvgHigh | Modbus PDF p.16 | `GridVoltMovAvgHigh` | over-voltage protection point on the sliding-average grid voltage, 0.1 V |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings) | `Grid Volt Mov Avg High(V)` | label only |
| HR 42/46/50 GridFreqLimit1/2/3Low | Modbus PDF p.16-17 | `GridFreqLimit1Low` / `GridFreqLimit2Low` / `GridFreqLimit3Low` | level 1/2/3 under-frequency protection point, 0.01 Hz |
|  | 18kPV LCD | `LF1` / `LF2` / `LF3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.01 Hz, `Hz` |
|  | 18kPV manual p.50 | `LF1` / `LF2` / `LF3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `Low Freq (LF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 Low(V)` (LF1), `Grid Freq Limit2 Low(V)` (LF2) | LF1 default 58.5 Hz (50.0-59.0), LF2 56.5 Hz (50.0-57.0); the labels carry `(V)` though the values are Hz; no level 3 |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings) | `Grid Freq Limit 1-3 Low (Hz)` | the lowest grid frequency the inverter accepts |
| HR 43/47/51 GridFreqLimit1/2/3High | Modbus PDF p.16-17 | `GridFreqLimit1High` / `GridFreqLimit2High` / `GridFreqLimit3High` | level 1/2/3 over-frequency protection point, 0.01 Hz |
|  | 18kPV LCD | `HF1` / `HF2` / `HF3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.01 Hz, `Hz` |
|  | 18kPV manual p.50 | `HF1` / `HF2` / `HF3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `High Freq (HF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 High(V)` (HF1), `Grid Freq Limit2 High(V)` (HF2) | HF1 default 61.2 Hz (61.0-66.0), HF2 62.0 Hz (61.8-66.0); `(V)` as above; no level 3 |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings) | `Grid Freq Limit 1-3 High (Hz)` | the highest grid frequency the inverter accepts |
| HR 44/48/52 GridFreqLimit1/2/3LowTime | Modbus PDF p.16-17 | `GridFreqLimit1LowTime` / `GridFreqLimit2LowTime` / `GridFreqLimit3LowTime` | level 1/2/3 under-frequency protection time, in an undefined "main period" |
|  | 18kPV LCD | `LF1` / `LF2` / `LF3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `LF1` / `LF2` / `LF3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `Low Freq (LF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 Low Time`, `Grid Freq Limit2 Low Time` | LF1 default 300 s (180-1000 s), LF2 160 ms (160 ms-1000 s); same cycles note; no level 3 |
| HR 45/49/53 GridFreqLimit1/2/3HighTime | Modbus PDF p.16-17 | `GridFreqLimit1HighTime` / `GridFreqLimit2HighTime` / `GridFreqLimit3HighTime` | level 1/2/3 over-frequency protection time, in an undefined "main period" |
|  | 18kPV LCD | `HF1` / `HF2` / `HF3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `HF1` / `HF2` / `HF3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `High Freq (HF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 High Time`, `Grid Freq Limit2 High Time` | HF1 default 300 s (180-1000 s), HF2 160 ms (160 ms-1000 s); same cycles note; no level 3 |
| HR 54 MaxQPercentForQV | Modbus PDF p.17 | `MaxQPercentForQV` | maximum reactive power of the Q(V) curve, % |
| HR 55 V1L | Modbus PDF p.17 | `V1L` | Q(V) curve undervoltage point 1, 0.1 V |
| HR 56 V2L | Modbus PDF p.17 | `V2L` | Q(V) curve undervoltage point 2, 0.1 V |
| HR 57 V1H | Modbus PDF p.17 | `V1H` | Q(V) curve overvoltage point 1, 0.1 V |
| HR 58 V2H | Modbus PDF p.17 | `V2H` | Q(V) curve overvoltage point 2, 0.1 V |
| HR 59 ReactivePowerCMDType | Modbus PDF p.17 | `ReactivePowerCMDType` | reactive-power command type 0-7: unity PF, fixed PF, default PF curve (US: Q(P)), custom PF curve, capacitive Q %, inductive Q %, Q(V) curve, Q(V) dynamic |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Reactive Power Type` | label only |
| HR 60 ActivePowerPercentCMD | Modbus PDF p.17 | `ActivePowerPercentCMD` | active-power percentage setting, %, 0-100 |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `Maximum Active Power(%)` | Rule 21 active power limit mode: default 100, 0-100 |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Active Power Percent (%)` | the inverter's maximum AC output, as a percentage |
|  | Monitor Center Overview p.22, p.41 | `Active Power Percent(%)` | caps the inverter's output power; p.41: on an 18kPV 100 % is 12 kW, 50 % is 6 kW |
| HR 61 ReactivePowerPercentCMD | Modbus PDF p.17 | `ReactivePowerPercentCMD` | reactive-power percentage setting, %, 0-60 |
|  | Lux LXP-LB-US 12K manual p.48 (18kPV) | `Constant Reactive Power` | constant reactive power mode: default 44 % of nameplate apparent power, 0-60 %; under/over-excited picked separately |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Reactive Power Percent (%)` | label only |
| HR 62 PFCMD | Modbus PDF p.17 | `PFCMD` | power-factor setting at 0.001: 750-1000 under-excited, 1750-2000 over-excited |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Constant Power Factor` | specified power factor mode: default 1, 0.8-1; under/over-excited picked separately |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `PF CMD` | label only |
| HR 25-62 | others | — | silent (no screen on the 12000XP or 6000XP; the 12000XP and 6000XP manuals and the Lux SNA-US manuals name none of them) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 25 GridVoltConnLow | Low limit (0.1 V) of the voltage window the grid must sit in before the inverter connects (with HR 26-28 and the HR 23 delay). Writes: 0-2299 on all three models (the 18kPV's with the defaults loaded). | adds: the 0.1 V scale and the write window. The Overview's 0-to-nominal agrees, but the traced windows split at a fixed 230 V rather than at a nominal that follows the grid setting (tested with defaults only) |
| HR 26 GridVoltConnHigh | High limit (0.1 V) of the grid-connect voltage window. Writes: 12000XP 2301-2999, 6000XP 2301-2999, 18kPV 2301-3200. | corrects: the Overview's 320 V ceiling holds on the 18kPV only; the 12000XP and 6000XP stop at 299.9 V. Adds: the 0.1 V scale |
| HR 27 GridFreqConnLow | Low limit (0.01 Hz) of the grid-connect frequency window. Writes: 12000XP and 6000XP 4501-5999, 18kPV 4500-5999. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | agrees (45 Hz to nominal). Adds: the 0.01 Hz scale |
| HR 28 GridFreqConnHigh | High limit (0.01 Hz) of the grid-connect frequency window. Writes: 12000XP and 6000XP 5001-6499, 18kPV 5001-6700. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | corrects: p.40 gives it a voltage range up to 320; it's a frequency, 50.01-64.99 or 67.00 Hz. Adds: the 0.01 Hz scale |
| HR 29 GridVoltLimit1Low | Level-1 under-voltage trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.1 V; writes 0-2299 on the 12000XP and 6000XP; on the 18kPV each level is bounded by its neighbours (UV1 ≥ UV2 ≥ UV3). | adds: the three levels, each with its own trip time (HR 31), the scale and the write limits |
| HR 30 GridVoltLimit1High | Level-1 over-voltage trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.1 V; writes 2301-2999 on the 12000XP and 6000XP, up to 3200 on the 18kPV with OV1 ≤ OV2 ≤ OV3. | adds: the three levels, each with its own trip time (HR 32), the scale and the write limits |
| HR 31 GridVoltLimit1LowTime | How long the grid must stay below the level-1 under-voltage point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 32 GridVoltLimit1HighTime | How long the grid must stay above the level-1 over-voltage point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 33 GridVoltLimit2Low | Level-2 under-voltage trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.1 V; writes 0-2299 on the 12000XP and 6000XP; on the 18kPV each level is bounded by its neighbours (UV1 ≥ UV2 ≥ UV3). | adds: the three levels, each with its own trip time (HR 35), the scale and the write limits |
| HR 34 GridVoltLimit2High | Level-2 over-voltage trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.1 V; writes 2301-2999 on the 12000XP and 6000XP, up to 3200 on the 18kPV with OV1 ≤ OV2 ≤ OV3. | adds: the three levels, each with its own trip time (HR 36), the scale and the write limits |
| HR 35 GridVoltLimit2LowTime | How long the grid must stay below the level-2 under-voltage point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 36 GridVoltLimit2HighTime | How long the grid must stay above the level-2 over-voltage point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 37 GridVoltLimit3Low | Level-3 under-voltage trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.1 V; writes 0-2299 on the 12000XP and 6000XP; on the 18kPV each level is bounded by its neighbours (UV1 ≥ UV2 ≥ UV3). | adds: the three levels, each with its own trip time (HR 39), the scale and the write limits |
| HR 38 GridVoltLimit3High | Level-3 over-voltage trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.1 V; writes 2301-2999 on the 12000XP and 6000XP, up to 3200 on the 18kPV with OV1 ≤ OV2 ≤ OV3. | adds: the three levels, each with its own trip time (HR 40), the scale and the write limits |
| HR 39 GridVoltLimit3LowTime | How long the grid must stay below the level-3 under-voltage point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 40 GridVoltLimit3HighTime | How long the grid must stay above the level-3 over-voltage point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 41 GridVoltMovAvgHigh | Over-voltage trip point (0.1 V) on a sliding average of the grid voltage, by the Modbus PDF (the averaging is not traced). 18kPV only: writes 2301-3200, default 2600; the 12000XP and 6000XP serve constant 0. | adds: everything but the label (v2.4.2 gives the label only) |
| HR 42 GridFreqLimit1Low | Level-1 under-frequency trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.01 Hz; writes 4501-5999 on the 12000XP and 6000XP, 4500-5999 on the 18kPV with UF1 ≥ UF2 ≥ UF3. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | adds: the three levels, each with its own trip time (HR 44), the scale and the write limits |
| HR 43 GridFreqLimit1High | Level-1 over-frequency trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.01 Hz; writes 5001-6499 on the 12000XP and 6000XP, up to 6700 on the 18kPV with OF1 ≤ OF2 ≤ OF3. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | adds: the three levels, each with its own trip time (HR 45), the scale and the write limits |
| HR 44 GridFreqLimit1LowTime | How long the grid must stay below the level-1 under-frequency point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 45 GridFreqLimit1HighTime | How long the grid must stay above the level-1 over-frequency point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 46 GridFreqLimit2Low | Level-2 under-frequency trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.01 Hz; writes 4501-5999 on the 12000XP and 6000XP, 4500-5999 on the 18kPV with UF1 ≥ UF2 ≥ UF3. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | adds: the three levels, each with its own trip time (HR 48), the scale and the write limits |
| HR 47 GridFreqLimit2High | Level-2 over-frequency trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.01 Hz; writes 5001-6499 on the 12000XP and 6000XP, up to 6700 on the 18kPV with OF1 ≤ OF2 ≤ OF3. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | adds: the three levels, each with its own trip time (HR 49), the scale and the write limits |
| HR 48 GridFreqLimit2LowTime | How long the grid must stay below the level-2 under-frequency point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 49 GridFreqLimit2HighTime | How long the grid must stay above the level-2 over-frequency point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 50 GridFreqLimit3Low | Level-3 under-frequency trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.01 Hz; writes 4501-5999 on the 12000XP and 6000XP, 4500-5999 on the 18kPV with UF1 ≥ UF2 ≥ UF3. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | adds: the three levels, each with its own trip time (HR 52), the scale and the write limits |
| HR 51 GridFreqLimit3High | Level-3 over-frequency trip point. Shown and edited on the 18kPV LCD's grid table; the 12000XP and 6000XP have no screen for it. In 0.01 Hz; writes 5001-6499 on the 12000XP and 6000XP, up to 6700 on the 18kPV with OF1 ≤ OF2 ≤ OF3. On the 12000XP a real unit runs on a 60 Hz grid outside its (50 Hz default) frequency limits, so there these frequency settings show no effect. | adds: the three levels, each with its own trip time (HR 53), the scale and the write limits |
| HR 52 GridFreqLimit3LowTime | How long the grid must stay below the level-3 under-frequency point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 53 GridFreqLimit3HighTime | How long the grid must stay above the level-3 over-frequency point before the inverter trips. On the 18kPV the LCD shows it as seconds at 0.01 s (writes 1-65535; emulator default 6). The 12000XP and 6000XP accept any word, and their unit (the Modbus PDF's "main period") is not proven. The register is in 0.01 s, not grid cycles: the 18kPV self-test times it at 10 ms per unit, and the Lux note's cycles are only how the factory presets were authored (see [Trip-time unit](#18kpv-trip-time-unit-firmware-trace-2026-12)). | — (silent) |
| HR 54 MaxQPercentForQV | Largest reactive power (%) the Q(V) curve may command, by the Modbus PDF. Writes 0-80, default 30. 18kPV only; the 12000XP and 6000XP serve constant 0. How the 18kPV uses it is not traced. | — (silent) |
| HR 55 V1L | Q(V) curve under-voltage point 1, 0.1 V, by the Modbus PDF. Any word accepted. 18kPV only; the 12000XP and 6000XP serve constant 0. How the 18kPV uses it is not traced. | — (silent) |
| HR 56 V2L | Q(V) curve under-voltage point 2, 0.1 V. Writes 0-2299, default 1920. 18kPV only; the 12000XP and 6000XP serve constant 0. How the 18kPV uses it is not traced. | — (silent) |
| HR 57 V1H | Q(V) curve over-voltage point 1, 0.1 V. Writes 0-3200, default 2520. 18kPV only; the 12000XP and 6000XP serve constant 0. How the 18kPV uses it is not traced. | — (silent) |
| HR 58 V2H | Q(V) curve over-voltage point 2, 0.1 V. Writes 2301-3200, default 2600. 18kPV only; the 12000XP and 6000XP serve constant 0. How the 18kPV uses it is not traced. | — (silent) |
| HR 59 ReactivePowerCMDType | Selects how reactive power is commanded: 0 unity PF, 1 fixed PF, 2 default PF curve, 3 custom PF curve, 4/5 capacitive/inductive reactive %, 6 Q(V) curve, 7 Q(V) dynamic (Modbus PDF meanings; no screen renders them). The 12000XP and 6000XP accept 0-6 (the 12000XP resets a stored 7 to 0); the 18kPV accepts 0-7. Default 0. | adds: everything but the label (v2.4.2 gives the label only) |
| HR 60 ActivePowerPercentCMD | Cap on the inverter's active output power, in whole % of rated (0-100, default 100; a stored value above 100 loads as 100 on the 12000XP). | agrees. Adds: the range and default |
| HR 61 ReactivePowerPercentCMD | Reactive-power setpoint in whole % (Lux: of nameplate apparent power). Writes: 12000XP and 6000XP 0-60 (12000XP default 0), 18kPV 0-80. | adds: everything but the label (v2.4.2 gives the label only) |
| HR 62 PFCMD | Power-factor setpoint at 0.001: 750-1000 one way, 1750-2000 the other (the Modbus PDF says under- / over-excited). The 12000XP and 6000XP accept both bands; the 18kPV took 750-1000 with its defaults loaded. Default 1000 (PF 1.000). | adds: everything but the label (v2.4.2 gives the label only) |

### Per-source detail

12000XP manual and HMI columns are the same for every row (12000XP manual: not mentioned; HMI:
no screen, no RAM reader), so each row shows only what differs. "fw bounds" =
the factory writer's accept window. Out-of-window writes get exception 3.
"dflt B" = the bare-boot value, the default set in use when the HR 0 low-byte
selector ≠ 8. "dflt A" = the other default set. Both are `sub_08012f06`.

| field(s) | attribute | Modbus PDF (p.15-17) | firmware (Modbus end) | rating |
|---|---|---|---|---|
| HR 25/29/33/37 — `*Low` voltage points (connect-low, UV1-3) | name | `GridVoltConnLow`, `GridVoltLimit{1,2,3}Low`: grid-connect low / UV level n trip point | distinct u16 each (`cd98`, `cd6c`, `cd6e`, `cd70`) | low (Modbus PDF only) |
|  | unit / scale / range | 0.1 V, "per grid regulation" | fw bounds **0-2299** (< 230.0 V); dflt B 1955 / 1955 / 1150 / 0; dflt A 1955 / 1955 / 345 / 0 | medium — bounds are 0.1 V-scale and sit below nominal, as a low limit should |
| HR 26/30/34/38 — `*High` voltage points (connect-high, OV1-3) | name | `GridVoltConnHigh`, `GridVoltLimit{1,2,3}High` | u16 `cd96`, `cd66`, `cd68`, `cd6a` | low |
|  | unit / scale / range | 0.1 V, per grid regulation | fw bounds **2301-2999** (230.1-299.9 V); dflt (A = B) 2530 / 2530 / 2645 / 2760 | medium |
| HR 27/42/46/50 — `*Low` frequency points (connect-low, UF1-3) | name | `GridFreqConnLow`, `GridFreqLimit{1,2,3}Low` | u16 `cd9c`, `cd84`, `cd86`, `cd88` | low |
|  | unit / scale / range | 0.01 Hz, per grid regulation | fw bounds **4501-5999** (45.01-59.99 Hz); dflt B 4700 / 4700 / 0 / 0; dflt A 4990 / 4980 / 4750 / 0 | medium |
| HR 28/43/47/51 — `*High` frequency points (connect-high, OF1-3) | name | `GridFreqConnHigh`, `GridFreqLimit{1,2,3}High` | u16 `cd9a`, `cd7e`, `cd80`, `cd82` | low |
|  | unit / scale / range | 0.01 Hz, per grid regulation | fw bounds **5001-6499** (50.01-64.99 Hz); dflt B 5050 / 5200 / 0 / 0; dflt A 5010 / 5020 / 5150 / 0 | medium |
| HR 31/32/35/36/39/40 — voltage trip times (UV/OV 1-3) | name | `GridVoltLimit{1,2,3}{Low,High}Time` | u16 `cd78`, `cd72`, `cd7a`, `cd74`, `cd7c`, `cd76`; **no bounds check** (any u16 accepted) | low |
|  | unit / scale / range | "main period" (unit not defined in the Modbus PDF) | dflt B 500 / 2000 / 10 / 100 / 0 / 8; dflt A 75 / 100 / 10 / 10 / 0 / 8 | low — unit unproven |
| HR 44/45/48/49/52/53 — frequency trip times (UF/OF 1-3) | name | `GridFreqLimit{1,2,3}{Low,High}Time` | u16 `cd90`, `cd8a`, `cd92`, `cd8c`, `cd94`, `cd8e`; no bounds check | low |
|  | unit / scale / range | "main period" | dflt B 10 / 215 / 0 / 0 / 0 / 0; dflt A 5 / 5 / 5 / 5 / 0 / 0 | low |
| GridVoltMovAvgHigh (HR 41) | all | `GridVoltMovAvgHigh`, 0.1 V, sliding-average OV point (Modbus PDF p.16) | **not served** — getter `reads=[]`, constant 0; no writer case between HR 40's and HR 42's | low (constant 0 on ceaa-07xx) |
| MaxQPercentForQV, V1L, V2L, V1H, V2H (HR 54-58) | all | %, 0.1 V ×4, Q(V) curve points (Modbus PDF p.17) | **not served** — `reads=[]`, constant 0; no writer case between HR 53's and HR 59's | low (constant 0 on ceaa-07xx) |
| ReactivePowerCMDType (HR 59) | name | `ReactivePowerCMDType` (Modbus PDF p.17) | u8 `cd63` | low |
|  | values / enum | 0 unity PF, 1 fixed PF, 2 default PF curve (US: Q(P)), 3 custom PF curve, 4 capacitive Q %, 5 inductive Q %, 6 Q(V) curve, 7 Q(V) dynamic | fw bounds **0-6**; sanitizer: stored ≥7 → 0; default 0. Black-box: `59:7` reject:3 ([docs/31 Q11](../../31-factory-quirks.md)) | 0-6: medium (fw window + Modbus PDF); **7: unsupported** (the Modbus PDF lists it, the factory rejects it; firmware against the Modbus PDF only, so a discrepancy rather than a rating conflict). Option meanings: low (Modbus PDF only — no HMI text to render) |
| ActivePowerPercentCMD (HR 60) | name / unit / range | `ActivePowerPercentCMD`, %, 0-100 (Modbus PDF p.17) | u8 `cd5c`; fw bounds **0-100**; sanitizer >100 → 100; default 100 | name low (Modbus PDF only); unit/range medium (fw = Modbus PDF) |
| ReactivePowerPercentCMD (HR 61) | name / unit / range | `ReactivePowerPercentCMD`, %, 0-60 (Modbus PDF p.17) | u8 `cd5d`; fw bounds **0-60**; sanitizer >60 → 0; default 0 | name low (Modbus PDF only); unit/range medium (fw = Modbus PDF) |
| PFCMD (HR 62) | name / scale / range | `PFCMD`, 0.001, 750-1000 (under-excited) or 1750-2000 (over-excited) (Modbus PDF p.17) | u16 `cd9e`; fw accepts **750-1000 ∪ 1750-2000** exactly; sanitizer outside → 1000; default 1000 | name low (Modbus PDF only); scale/range medium (fw = Modbus PDF) |

### Trace evidence

- **Modbus end (read):** holding getter `sub_0801d48c` serves each register from its own field in the block `0x2000cd5c..0x2000cd9f`, raw. u16 fields probe `0x1234 → 0x1234`; HR 59-61 are u8, zero-extended (`0x34 → 0x0034`). HR 41 and HR 54-58: `reads=[]`, constant 0 (`/home/user/trace/hr_ram.txt`).
- **Modbus end (write):** writer `sub_0801f596`, cases from `0x080201b4` (HR 27) to `0x08020746` (HR 62), in register order. Bounds as tabled; a changed value sets a change flag (bit 6). No case exists for HR 41 or HR 54-58. **Their write verdict is untested** (not in the T24 sweep).
- **Defaults:** `sub_08012f06` picks one of two default sets from the low 5 bits of `0x2000c867` (the byte served as HR 0's low byte): `== 8` → set A, else set B. The bare-boot emulator state uses set B. Both sets hold 50 Hz-grid values (e.g. connect 47.00-50.50 Hz) even though the 12000XP ships at 60 Hz. An earlier version of this note assumed a provisioned unit's config flash overrides them. A real 12000XP running on a 60 Hz grid still holds set B (see [Real-unit capture](#real-unit-capture-12000xp)), so on this model they are what ships.
- **Sanitizer:** `sub_08013808` (config-load check) clamps only HR 59-62 (and HR 23/24/63/64-66). The V/F points and times are not re-checked on load.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` → six functions: defaults, sanitizer, flash validator `sub_08016652`, getter, writer, `sub_0801319a` (`cd65` only). **No HMI reader or editor.** No grid-protection label in `reference/strings_xref.csv`.
- **Render check:** not applicable (no screen shows these fields).

### Real-unit capture (12000XP)

`lxp-factory/dongle-packet-dumps/12000xp-init.pcap` (the dongle's cloud upload of a physical
12000XP, decoded with `tools/lxp_pcap.py`; black-box, not a rating signal) carries one func-`0x03`
read of HR 0-79 next to func-`0x04` reads of IR 0-380. The unit was in IR 0 state `0x10`
(Battery on-grid), with IR 15 = 6000/6010 (60.00/60.10 Hz) and IR 12 = 241.8 V. Its holding
registers in this range are **exactly default set B**:

| HR | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 42 | 43 | 44 | 45 | 46-58 | 59 | 60 | 61 | 62 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 1955 | 2530 | 4700 | 5050 | 1955 | 2530 | 500 | 2000 | 1150 | 2645 | 10 | 100 | 0 | 2760 | 0 | 8 | 4700 | 5200 | 10 | 215 | 0 | 0 | 100 | 0 | 1000 |

- **A 60 Hz grid is outside every frequency window here.** Connect range 47.00-50.50 Hz (HR 27/28)
  and OF1 52.00 Hz (HR 43), yet the unit is on the grid at 60.0 Hz. So on the 12000XP these
  registers don't decide whether the grid is accepted. Inference (not proven): the 12000XP is an
  off-grid inverter that never exports, and it qualifies its AC input by `AC Input Range` (HR 146,
  APL/UPS) instead. The grid-code tables are kept from the hybrid platform, where the 18kPV uses and
  shows them ([18kPV](#18kpv)).
- **So the 18kPV's 0.01 s trip-time unit can't be tested on this unit:** its trip times were never
  set for a real grid code. **They never reach the DSP** ([12000XP: no consumer](#12000xp-trip-times-have-no-consumer-2026-12)), so on the 12000XP these fields are stored and served only.
- Catalogued as [docs/31 Q24](../../31-factory-quirks.md). Ratings are unchanged. Downstream maps may want to mark HR 25-62 as "no observed effect" on the
  12000XP rather than publishing 50 Hz limits as if they were enforced.

### 12000XP: trip times have no consumer (2026-12)

The question was what the Modbus PDF's "main period" means on the 12000XP. The 18kPV answer (0.01 s) doesn't carry over, because no 12000XP image has the 18kPV's preset table. The trace shows that no code on the 12000XP ever acts on these values, so the "unit" has no behaviour to measure.

**1. The ARM never sends them to the DSP.**
- Image: `ceaa-07xx_vE_260214`. Harness: the `tools/dsp_push_matrix.py` method, with each value written on its own fresh boot and every config block built afterwards.
- Every one of HR 25-40 and 42-53 stores both of two different test values. None of them changes a single byte of any config block 0-11, across the full 64-byte frame, not only the 0x15-0x34 payload the standard sweep compares. HR 41 is inert, as before.
- Control in the same run: HR 21 = 1 vs 2 moves block 0 `0x2c`, its known slot.
- So the DSP config push carries none of the grid-connect points, trip points or trip times.

**2. Nothing on the ARM reads the trip times either.**
- `tools/ramxref.py 0x2000cd5c 0x2000cda0` lists six functions: the defaults writer `sub_08012cd8`, the sanitizer `sub_08013808`, the flash validator `sub_08016652`, the getter `sub_0801d48c`, the writer `sub_0801f438`, and `sub_0801319a`, which writes `cd65` only.
- The sanitizer reads only the byte fields `cd5c`-`cd64` and the PF word `cd9e`. None of the trip-time words (`cd72`-`cd7c`, `cd8a`-`cd94`) has a reader other than the Modbus getter.
- The other code that loads the block's base address (`0x2000cd5c`) uses offsets `+0x6c` and up, which are fields past this block.

**3. The DSP has no copy to act on.**
- The 12000XP DSP (`CEAA-xx09_vE_260113`, decompiled with Ghidra and the C28x module, [docs/56 §5 setup](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)) gets its settings only through those config blocks. So it cannot see HR 25-53.
- It raises W018 (grid frequency out of range) from its own internal flag word (`0xAFA1` bits `0x400`/`0x800`, in `FUN_0009752b`), not from any Modbus-set limit. Of the 12000XP's ARM default values (1955, 2530, 4700, 5050, 2645, 2760, 5200), none appears as a compared limit in the DSP decompile. The only hit is one unrelated assignment, `0xAF31 = 5200`, so the default set isn't duplicated on the DSP as a constant table either.
- How the DSP times its own grid trips (probably by `AC Input Range`, HR 146, which does reach block 0 `0x1a`) was not traced further.

**What changes:**
- On the 12000XP, the trip times (and the other HR 25-53 points) are **stored-only**: written, saved to flash and served back, with no effect anywhere on the ARM or the DSP. The "main period" has no unit to prove on this model, and IR/HR ratings for its unit stay as they are.
- This supports the off-grid inference above (docs/31 Q24): the unit's grid acceptance is decided elsewhere.
- If the bit-level and field-level "never used" rule you were considering is adopted, these rows are candidates for it. Under the current rules n/a means not served, so ratings are unchanged.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 25 63 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

**LCD:** the Advanced grid-regulation pages (p43 editable, p44/p45 shown) hold a table of trip levels. Each row is a level, with a threshold field and an `S` time field:

| level | threshold reg → VP | time reg → VP | LCD format |
|---|---|---|---|
| `LV1` / `LV2` / `LV3` | HR 29 → `515C`, 33 → `515E`, 37 → `5160` | HR 31 → `515D`, 35 → `515F`, 39 → `5161` | threshold s16 3.1 `V`; time u16 3.2 `S` |
| `HV1` / `HV2` / `HV3` | HR 30 → `5156`, 34 → `5158`, 38 → `515A` | HR 32 → `5157`, 36 → `5159`, 40 → `515B` | as above |
| `LF1` / `LF2` / `LF3` | HR 42 → `5168`, 46 → `516A`, 50 → `516C` | HR 44 → `5169`, 48 → `516B`, 52 → `516D` | threshold s16 2.2 `Hz`; time 3.2 `S` |
| `HF1` / `HF2` / `HF3` | HR 43 → `5162`, 47 → `5164`, 51 → `5166` | HR 45 → `5163`, 49 → `5165`, 53 → `5167` | as above |

All 24 links were proven by seeding the RAM (`= reg`). The RAM is the settings struct, `0x20008912`-`0x20008940`.

- **Time unit (resolved on 18kPV):** the LCD shows the trip times as `S` with two decimals: the VP is the register unchanged (seeded, `= reg`) and the DGUS field is u16 3.2, so raw 6 renders `0.06` next to `S`. The 18kPV manual's Advanced-settings figure (p.50) is the same page (LCD p43) and shows each level with a `V`/`Hz` box and an `S` box. So LCD + manual agree on seconds, and the rendering fixes the scale at 0.01 s. The Modbus PDF's "main period" is a unit disagreement only (it agrees these are the level-*n* trip times), which the rendering overrides under [provenance.md](provenance.md#which-sources-can-earn-which-rating): rated **very high**, not conflict. The factory default of 6 (0.06 s) is short for a trip delay but plausible for an emulator default set, and a provisioned unit's grid standard overwrites it. A real-unit reading would still be welcome as a cross-check.
- **Thresholds:** LCD `V` 3.1 / `Hz` 2.2 = the Modbus PDF's 0.1 V / 0.01 Hz, and the 18kPV manual's p.50 figure labels each level `HV1`-`HV3`, `LV1`-`LV3`, `HF1`-`HF3`, `LF1`-`LF3` with `V` / `Hz`: **very high**. The manual's text only says to pick the grid regulation (p.50). It gives no trip values or ranges, so the write limits below are firmware-only.
- **Not on the LCD or in the 18kPV manual:** HR 25-28 (connect range), 41, 54-62. `dwin_vp_trace.py --settings` finds no VP for their RAM, and the manual was searched for connect range, Q(V), power factor, reactive, active power, PF: nothing. They stay **medium** (firmware + Modbus PDF).

**Write limits** (`trace18k.py --defaults`: the factory defaults are loaded first). The limits depend on the neighbouring values, so each one below holds only with the defaults in place:

| reg | default | accepted |
|---|---|---|
| HR 25 / 56 | 1920 | 0-2299 |
| HR 26 / 41 / 58 | 2600 | 2301-3200 |
| HR 27 | 4750 | 4500-5999 |
| HR 28 | 5150 | 5001-6700 |
| HR 29 (UV1) | 1840 | 1840-2299: UV1 may not drop below UV2 |
| HR 33 (UV2) | 1840 | 1840 only: it lies between UV1 and UV3 |
| HR 37 (UV3) | 1840 | 0-1840 |
| HR 30 / 34 / 38 (OV1-3) | 2645 | 2301-2645 / 2645 / 2645-3200: OV1 ≤ OV2 ≤ OV3 |
| HR 42 / 46 / 50 (UF1-3) | 4750 | 4750-5999 / 4750 / 4500-4750 |
| HR 43 / 47 / 51 (OF1-3) | 5150 | 5001-5150 / 5150 / 5150-6700 |
| all trip times | 6 | 1-65535 |
| HR 54 / 61 | 30 / 100 | 0-80 |
| HR 57 | 2520 | 0-3200 |
| HR 59 | 0 | 0-7 |
| HR 60 | 100 | 0-100 |
| HR 62 | 1000 | 750-1000 |

So the absolute bounds are: voltage 0.1 V, UV ≤ 229.9 V, OV 230.1-320.0 V; frequency 0.01 Hz, UF 45.00-59.99 Hz, OF 50.01-67.00 Hz. The defaults loaded in emulation are 50 Hz-style values (47.50/51.50 Hz). A unit set up for a 60 Hz grid standard would hold different ones.

### 18kPV trip-time unit: firmware trace (2026-12)

The Lux 18kPV manual (p.46/50) says trip times are entered as a count of grid cycles. One 60 Hz cycle is 16.7 ms, close enough to 0.01 s to need proving. FAAB-1Bxx's bytecode settles it: **the register is 0.01 s on the 18kPV.** The cycle counts are real, but they live one step earlier, in how the factory grid-standard presets were worked out.

**1. The self-test times a trip-time unit as 10 ms.**
- SysTick is set up with a reload of 72000 at 72 MHz (`sub_0802ab4a(0x11940)`), so it ticks every **1 ms**. Its handler is `sub_08028e98` (vector 15 → `0x08028f17`). It counts `0x20009978` to 1000 for a 1 s job, and runs the task table at `0x20008bdc` (stride 0x14, period at +0xa).
- The control task `sub_08014194` re-arms its own slot with period **20 ticks (20 ms)** (`strh #0x14 → [0x20008bdc+0x5a]`). Every 20 ms it calls `sub_08011850` and the self-test step loader `sub_080125d8`.
- The step loader copies the trip-time register **raw** into `0x20009a26` (IR 73). For example, step 1 is HR 31: `ldrh [0x200088ec+0x2c]` → `strh 0x20009a26`, with no scaling.
- The comparator `sub_0801221c` (run from that 20 ms task) sets its count limit to `IR73 >> 1`. It counts 20 ms passes while the measured value is past the limit. When the count passes the limit, it trips.
- So the trip happens after (T/2) × 20 ms = **T × 10 ms**, where T is the raw register value.
- **The measured trip time is in real ms.** While a test step runs (`0x20009b1f` = 1), SysTick adds 1 to `0x20009a2c` every 1 ms. At the trip this is copied to `0x20009a2a` (IR 75). The step result `0x20009b1e` is set to 3 only if (T/2 − 1) × 20 ≤ IR 75 ≤ (T/2 + 1) × 20 ms, otherwise to 2. 3 reads as pass.
- With T = 1298 (Rule 21 HV1), the self-test expects a trip at 12.98 s ± 20 ms. If T were 60 Hz cycles, the inverter would trip at 21.6 s and its own self-test would fail.

**2. The factory presets were authored as cycle counts and stored as 0.01 s.**
- The preset tables are at `0x0802b1ec` (208 V base) and `0x0802b3cc` (240 V base), followed by level-2 and level-3 tables. Each record is 8 u16: V low / V high (0.1 V), F low / F high (0.01 Hz), then the four trip times.
- The 240 V Rule 21 record matches the photographed 18kPV LCD exactly: L1 `2112 2640 5850 6120 2098 1298 29248 30598`.
- Each Rule 21 time is floor(N × 100 / 60) for a whole number N of 60 Hz cycles. For example, 1298 = 779 cycles, 2098 = 1259, 29248 = 17549 and 30598 = 18359. The level-2 and level-3 times work the same way (13 = 8 cycles, 198 = 119, 933 = 560, 1066 = 640).
- A 50 Hz record (48.50/51.20 Hz) holds `2518 1558 29098 30718`, which is the **same** cycle counts divided by 50: 1259, 779, 14549 and 15359. The cycle counts were converted to 0.01 s for each grid's nominal frequency before they went into the table.
- Generic records use round 0.01 s values (2100, 1300, 30000, 18000, 200, 16, 120).
- The ARM never multiplies by a cycle period at run time. The trip time is compared, displayed (LCD u16 3.2 `S`) and self-tested as the raw value.
- The same Rule 21 record is in every 18kPV ARM release in lxp-factory and luxpower_firmware (FAAB-10xx/11xx 2023 through 21xx 2025). The 12000XP and 6000XP ARM and DSP images don't contain it, so this proves nothing for them.

**3. HR 179 b5 `TriptimeUnit` doesn't switch anything on the ARM.**
- Bit 5 of settings byte `+0xca` (`0x200089b6`) is never tested: no `ubfx #5`, no `tst #0x20` and no shift to bit 5 among the 45 byte accesses.
- It is only cleared (`ands #0xdf`) by the factory-default loader `sub_08016590`, so it defaults to 0. It still reaches the DSP inside the whole FunctionEn2 word, and the 18kPV DSP image isn't in lxp-factory, so a DSP-side effect isn't ruled out.

**What changes:**
- The 18kPV trip-time rows stay **very high**. The unit (0.01 s) was already set by the LCD rendering. This trace explains the Lux cycles note instead of contradicting it: it's a description of how the presets were worked out, not a second unit.
- The 12000XP's "main period" is still unproven.
- IR 73 is now known to be in 0.01 s, not the Modbus PDF's ms (see [IR071_075](IR071_075-AutoTest.md)).

### Never used on the 12000XP (2026-12)

HR 25-40, 42-53 and 59-62 now rate **n/a (unused)** on the 12000XP under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule. HR 41 and 54-58 were already n/a (not served).
- **Static:** inside the block `0x2000cd5c..0x2000cd9f`, only these touch the fields:
  - the defaults writer (`sub_08012cd8`, plus the byte inits at `0x08013012`);
  - the sanitizer `sub_08013808`, which only clamps the byte fields and HR 62;
  - the Modbus getter `sub_0801d48c` and writer `sub_0801f438`;
  - the flash check `sub_08016652`.

  Every other literal-pool load of the block base accesses offsets `+0x44` and up, which are other fields.
- **DSP:** all 32 registers store both test values and move no byte. Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run.
- The old ratings (including the Monitor Center highs on HR 25-28 and HR 60) stay in the cells. Their meaning is still documented in the Labels & descriptions rows; on the 12000XP the field just has no effect.

### 6000XP: the DSP discards the trip times (2026-12)

The 6000XP does send its trip times to the DSP. The question was what the DSP does with them. The answer is nothing: its config parser has no case for the block that carries them, nor for the block carrying the trip points. So the "main period" has no unit to find on this model either.

**1. Where the ARM puts them.**
- Image: `ccaa-xx12xx_comm_250806`. Harness: `tools/dsppush6k.py` (filler `sub_08020a50`).
- **Block 10** carries the trip times raw, BE16, at frame offsets `0x15` HR 27, `0x17` HR 32, `0x19` HR 36, `0x1b` HR 40, `0x1d` HR 31, `0x1f` HR 35, `0x21` HR 39, `0x27` HR 45, `0x29` HR 44, `0x2b` HR 49, `0x2d` HR 48. HR 31 = `0x1234` and HR 44 = `0x0abc` land byte for byte, so the ARM sends the register value unchanged.
- **Block 8** carries HR 23 (`0x1a`), HR 24 (`0x19`), HR 28, 29, 30, 33, 34, 38, 42 and 43.
- Every grid-protection field the sweep sees move lands in block 8 or 10 and nowhere else.

**2. The DSP drops blocks 8 and 10.**
- Image: `CCAA-xxxx12_dsp_251010_3`, decompiled with Ghidra and the C28x module ([docs/56 §5 setup](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)).
- The parser is `FUN_003ee572`, called as `FUN_003ee572(0x14)` from `FUN_003eea74`. It reads the block id from its receive buffer `0x98c0` at `+0x14`.
- The machine code tests that id against 0, 1, 2, 3, 4, 5, 6, 7 and 9 in turn (`BF 0x3ee6a7,NEQ` at `0x3ee57c`, then `CMPB AL,#n` at `0x3ee6a7` … `0x3eea4c`). When the test for 9 fails it branches straight to the function's return (`0x3eea72`). There is no comparison with 8 or 10, so those blocks are received and ignored. The decompile agrees: it has branches for ids 0-7 and 9 only. (The `CMPB AL,#8` at `0x3ee5ed` tests a field inside block 0, not the block id.)
- The DSP block-9 branch reads BE16 + byte + BE32, which is the exact shape of the ARM's block 9 (`00 00 02 00 00 00 00`), so the ids line up one to one.
- No other function reads that receive buffer. The other code nearby is the transmit copy into `0x98fc` (`FUN_003f5165`) and a buffer clear (`FUN_003f515e`).

**3. The ARM doesn't use the trip times itself.**
- RAM: `0x200068c2`-`0x200068cc` (HR 32, 36, 40, 31, 35, 39) and `0x200068da`-`0x200068e2` (HR 45, 49, 44, 48), found by writing test values.
- `tools/ramxref.py` and a scan for loads through the settings base pointer list four functions only: the defaults writer `sub_08014d28`, the block filler `sub_08020a50`, the Modbus getter `sub_0803468c` and the Modbus writer `sub_08036524`.
- The block-8 points (HR 28-30, 33, 34, 38, 42, 43) have the same four readers.
- ~~**HR 23 and HR 24 are the exception.** `sub_0801f092` reads their bytes (`0x200068b1`/`b2`), so connect and reconnect time are live on the ARM even though the DSP ignores block 8.~~ **Corrected (2026-12):** `ramxref` filed that read under the wrong function. The code at `0x0801f0da` is a separate routine with no prologue that starts right after `sub_0801f092`'s return, and its only caller is the block-8 filler (`0x08021442`). It packs HR 23/24 (and HR 59-61, 63) into the block-8 staging words `0x200071d8`/`0x200071dc`. So HR 23/24 have no ARM consumer either: on `ccaa-xx12xx` they only ride block 8 ([HR 59-62 trace](#hr-59-62-never-used-on-either-model-2026-12)).

**What changes:**
- On the 6000XP, the trip times and trip points are **sent but ignored**: the ARM packs them into blocks 8 and 10, and this DSP release discards both. As on the 12000XP, the "main period" has no behaviour to measure here, and the unit stays unproven outside the 18kPV.
- The 6000XP ARM defaults are HR 31 500, HR 32 2000, HR 35 10, HR 36 100, HR 39 0, HR 40 8, HR 44 10, HR 45 215, HR 48/49 0. They give no hint at the unit either.
- **Ratings: 19 cells moved to n/a (owner decision, 2026-12).** Part 2 of the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) asked that no config-block byte moves. Here bytes do move, but the DSP parser discards the blocks, and the owner amended part 2 to accept that receive-side proof. HR 27-36, 38-40, 42-45, 48 and 49 now rate n/a on the 6000XP: 2 were high (HR 27, 28, through the Monitor Center rule), 7 medium and 10 low. HR 23 and 24 keep their ratings (the reason first given, an ARM reader, was wrong; the newer DSP `CCAA-xxxx15` does use them, see [below](#hr-59-62-never-used-on-either-model-2026-12)). HR 46, 47, 50 and 51 store only one test value, so the sweep proves nothing for them and they keep theirs too.
- ~~Only one 6000XP DSP release is in lxp-factory, so a later release could start parsing blocks 8 and 10.~~ *Update (2026-12):* lxp-factory now has `CCAA-xxxx15_260519` (paired with ARM `ccaa-xx15xx_260519`). Its parser gained a block-8 case, but it reads only bytes `0x15`-`0x1c`. The trip points sit after that in block 8 and are still never read, and block 10 still has no case. So these 19 n/a cells hold on that release too ([details](#hr-59-62-never-used-on-either-model-2026-12)).

### Never used on the 6000XP (2026-12)

HR 25, 26, 37, 52 and 53 now rate **n/a (unused)** on the 6000XP. *Update:* HR 27-36, 38-40, 42-45, 48 and 49 have since followed, on receive-side proof ([DSP trace](#6000xp-the-dsp-discards-the-trip-times-2026-12)). Unlike the 12000XP, the 6000XP **pushes** most of this block to the DSP (HR 27-36, 38-40, 42-45, 48, 49, trip times included; HR 46, 47, 50, 51 store only one test value). Only these five move nothing and have no reader beyond the defaults, the sanitizer and the Modbus getter/writer. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### HR 59-62: never used on either model (2026-12)

**Question (owner, 2026-12):** HR 59-62 (reactive-power type, active-power %, reactive-power %, PF) reach the DSP on some units. Does the DSP use them, or pass them on to another processor? **Answer:** no, on every image in lxp-factory for both models. They are stored and served, and nothing acts on them.

**12000XP (`ceaa-07xx_vE_260214`): they never leave the ARM.**
- Readers of `cd5c`/`cd5d` (HR 60/61), `cd63` (HR 59) and `cd9e` (HR 62), from `tools/ramxref.py`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808`, the flash check `sub_08016652` (HR 60/61 only), the getter `sub_0801d48c` and the writer `sub_0801f596`. No staging copy, no block filler.
- Re-swept with blocks 0-15 (not just 0-11), full frames, two values per register on separate fresh boots (HR 59 1/5, HR 60 37/90, HR 61 10/50, HR 62 800/1900): no byte moves. Block 9 `0x17`-`0x1b` differs between any two boots, even with the same value written twice, so it is clock-driven residue. Control: HR 21 bit 1 moves block 0 `0x2c`.
- So the DSP and any processor behind it never see these values. Which processor sits on the far end of USART2 or USART3 (the [contested](../ARM-USART2-safety.md) peer question) doesn't change this.

**6000XP: they reach the DSP in block 8, and the DSP doesn't use them.**
- **ARM, both releases.** `ccaa-xx12xx_comm_250806` (`tools/dsppush6k.py`): HR 59 → block 8 `0x16`, HR 61 → `0x17`, HR 60 → `0x18`, HR 62 → `0x1d`/`0x1e`, and nowhere else in blocks 0-15. The path is the staging routine `0x0801f0da`, which builds `0x200071d8` = {HR 60, HR 61, HR 59, HR 63} and `0x200071d8+4` = {HR 24, HR 23 in the top bytes}; the filler `sub_08020a50` writes both words big-endian at `0x15`/`0x19`, then HR 62. `ccaa-xx15xx_260519` (static) has the same shape: staging `0x08020ee4` (only caller, the block-8 filler at `0x0802328a`) from settings base `0x20009df8`. The getter's cases there confirm the offsets: HR 59 +7, HR 60 +0, HR 61 +1, HR 62 +`0x42`, HR 63 +8, HR 23 +`0x94`, HR 24 +`0x96`. In that release HR 23/24 are u16s, and they fill the whole second word.
- **Other ARM readers, both releases:** the defaults writer, the sanitizer, the config-flash load, the getter and the writer. None of them feeds another link, including the USART1 PV link.
- **DSP `CCAA-xxxx12_dsp_251010_3`:** the parser `FUN_003ee572` has no block-8 case ([trace](#6000xp-the-dsp-discards-the-trip-times-2026-12)). Block 8 is received and dropped.
- **DSP `CCAA-xxxx15_260519`:** the parser `FUN_003ee56d` adds a block-8 case. It reads two big-endian u32s, `0x15`-`0x18` into `0x9b08` and `0x19`-`0x1c` into `0x9b0a`, sets the received bit `0x9d00 |= 0x100`, and reads no further. So HR 62 (`0x1d`) isn't read off the frame at all.
  - `0x9b0a` (HR 23/24) is live. `FUN_003f0872` loads its low or high word (HR 23 or HR 24, chosen by state bit `0x9ac5 & 0x80`) × 50 into the count limit `0x9683` of a timer. This fits a connect/reconnect delay counted in 20 ms steps (inferred).
  - `0x9b08` (HR 63/59/61/60) has **no reader**. Across every Ghidra-resolved reference in the image, it appears only as the destination of the two `MOVL` stores in the parser. Every non-blank word outside the analysed code was also force-disassembled (`tools/ghidra/Gaps.java`): no reference, and no direct-page access to `@0x8`/`@0x9` under `DP 0x26c`. The image's one unresolved `@0x8` access (`FUN_003f2176`) follows a call to `FUN_003f14dd`, which leaves `DP` at `0x271`, so it touches `0x9c48`. No `XARn` is loaded with an address in `0x9b00`-`0x9b0f`.
- **No relay to another processor.** The xx15 DSP's only communication peripherals in use (peripheral frames as mapped for the F2803x) are SCI-A, the ARM link (TX copy `FUN_003f5289` from the frame built at `0x9d0b`), and eCAN-A, which docs take as the parallel link. No SPI, I2C or LIN registers are referenced, and no CLA instructions appear. A relay would first have to read `0x9b08`, and nothing does. The xx12 DSP never stores the block at all: its receive buffer `0x98c0` is read only by the frame handler (header bytes up to `+0x13`) and the parser.
- **Part 3:** no 6000XP LCD field shows any of the four (6000XP traced: no).

**What changes:**
- **6000XP ratings: HR 59-62 move to n/a (unused).** The proof is receive-side on `ccaa-xx12xx` + `CCAA-xxxx12`, where block 8 is dropped, under the amended part 2 of the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12). HR 60's was high (Monitor Center), the other three were medium. On `ccaa-xx15xx` + `CCAA-xxxx15` the block is parsed but the field is never read. The owner accepted that as proof (2026-12, the parsed-but-never-read branch of [part 2](provenance.md#never-used-fields-owner-decision-2026-12)), so the cells hold on both releases.
- HR 23/24 on the 6000XP keep their ratings. Their first stated reason (an ARM reader) was wrong, and the real use is on the xx15 DSP. *(Follow-up: they rate n/a on the 12000XP; see [HR023_024](HR023_024-ConnectTime_ReconnectTime.md#never-used-on-the-12000xp-used-on-the-newer-6000xp-2026-12).)*
- HR 63 rides in the same dead word on the 6000XP (block 8 `0x15`). *Done (2026-12):* it now rates n/a on the 6000XP and the 12000XP ([HR063](HR063-PowerSoftStartSlope.md#never-used-on-the-12000xp-or-6000xp-2026-12)).
- **Physical cross-check (suggested):** set HR 60 to 10 % on a loaded 6000XP and a 12000XP. If the trace is right, output power isn't capped on either.

### Terminology / discrepancies

- Modbus PDF wording swaps "level" and "class" for the same protection tier (p.16-17). Both mean stage 1/2/3.
- Modbus PDF HR 27/28 describe themselves as a *voltage* range though they're the frequency (0.01 Hz) connect limits (p.15). Copy-paste in the Modbus PDF; the fw bounds (45-65 Hz) confirm frequency.
- "Main period" is never defined in the Modbus PDF. On the 12000XP (no HMI field) the times can't be converted to seconds from this evidence, and no code there consumes them: they never reach the DSP and nothing on the ARM reads them ([trace](#12000xp-trip-times-have-no-consumer-2026-12)). A real 12000XP still holds the 50 Hz default set on a 60 Hz grid, so its values don't help either ([Real-unit capture](#real-unit-capture-12000xp)). On the 18kPV the LCD and the 18kPV manual figure show them as seconds at 0.01 s (see 18kPV); whether the 12000XP uses the same unit is not proven. On the 6000XP the ARM sends them to the DSP raw, but the DSP config parser discards that block, so there is nothing to measure there either ([trace](#6000xp-the-dsp-discards-the-trip-times-2026-12)). The Lux manual's "grid cycles" are explained on the 18kPV: the factory presets were worked out as cycle counts and stored as 0.01 s ([trace](#18kpv-trip-time-unit-firmware-trace-2026-12)).
- HR 59 value 7 (`QV_Dynamic`): the Modbus PDF lists it, the 12000XP factory rejects it (the 18kPV accepts 0-7).
- HR 46-51 boot 0 under set B is outside the writer's window (4501-5999 / 5001-6499). Most likely 0 means "level unused", but that's not proven.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 25** `GridVoltConnLow`, 12000XP: Monitor Center Overview p.22, p.40 "Grid Volt Connect Low(V)".
- **HR 25** `GridVoltConnLow`, 18kPV: Monitor Center Overview p.22, p.40 "Grid Volt Connect Low(V)".
- **HR 25** `GridVoltConnLow`, 6000XP: Monitor Center Overview p.22, p.40 "Grid Volt Connect Low(V)".
- **HR 26** `GridVoltConnHigh`, 12000XP: Monitor Center Overview p.22, p.40 "Grid Volt Connect High(V)".
- **HR 26** `GridVoltConnHigh`, 18kPV: Monitor Center Overview p.22, p.40 "Grid Volt Connect High(V)".
- **HR 26** `GridVoltConnHigh`, 6000XP: Monitor Center Overview p.22, p.40 "Grid Volt Connect High(V)".
- **HR 27** `GridFreqConnLow`, 12000XP: Monitor Center Overview p.22, p.41 "Grid Freq Connect Low(Hz)".
- **HR 27** `GridFreqConnLow`, 18kPV: Monitor Center Overview p.22, p.41 "Grid Freq Connect Low(Hz)".
- **HR 27** `GridFreqConnLow`, 6000XP: Monitor Center Overview p.22, p.41 "Grid Freq Connect Low(Hz)".
- **HR 28** `GridFreqConnHigh`, 12000XP: Monitor Center Overview p.22, p.40 "Grid Freq Connect High(Hz)".
- **HR 28** `GridFreqConnHigh`, 18kPV: Monitor Center Overview p.22, p.40 "Grid Freq Connect High(Hz)".
- **HR 28** `GridFreqConnHigh`, 6000XP: Monitor Center Overview p.22, p.40 "Grid Freq Connect High(Hz)".
- **HR 60** `ActivePowerPercentCMD`, 12000XP: Monitor Center Overview p.22, p.41 "Active Power Percent(%)", the maximum output power.
- **HR 60** `ActivePowerPercentCMD`, 18kPV: Monitor Center Overview p.22, p.41 "Active Power Percent(%)", with an 18kPV example (100 % = 12 kW output).
- **HR 60** `ActivePowerPercentCMD`, 6000XP: Monitor Center Overview p.22, p.41 "Active Power Percent(%)".
- **HR 41** `GridVoltMovAvgHigh`, 18kPV: 18kPV manual v2.4.2 p.50 web setting `Grid Volt Mov Avg High(V)` (Installer Settings, a Monitor Center chapter).
- **HR 59** `ReactivePowerCMDType`, 18kPV: 18kPV manual v2.4.2 p.49 web setting `Reactive Power Type` (Installer Settings, a Monitor Center chapter).
- **HR 61** `ReactivePowerPercentCMD`, 18kPV: 18kPV manual v2.4.2 p.49 web setting `Reactive Power Percent (%)` (Installer Settings, a Monitor Center chapter).
- **HR 62** `PFCMD`, 18kPV: 18kPV manual v2.4.2 p.49 web setting `PF CMD` (Installer Settings, a Monitor Center chapter).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** the grid-protection registers pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py) — HR 25-40, 43-49, 51-53, 59-61 of this range) round-trip **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). Registers in this range not in `SETTINGS_MAP` (e.g. HR 62) have no persistence test.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 25 | GridVoltConnLow | u16 `0x200068e8` raw | `1955` | silent |
| HR 26 | GridVoltConnHigh | u16 `0x200068e6` raw | `2530` | silent |
| HR 27 | GridFreqConnLow | u16 `0x200068ec` raw | `4700` | silent |
| HR 28 | GridFreqConnHigh | u16 `0x200068ea` raw | `5050` | silent |
| HR 29 | GridVoltLimit1Low | u16 `0x200068bc` raw | `1955` | silent |
| HR 30 | GridVoltLimit1High | u16 `0x200068b6` raw | `2530` | silent |
| HR 31 | GridVoltLimit1LowTime | u16 `0x200068c8` raw | `500` | silent |
| HR 32 | GridVoltLimit1HighTime | u16 `0x200068c2` raw | `2000` | silent |
| HR 33 | GridVoltLimit2Low | u16 `0x200068be` raw | `1150` | silent |
| HR 34 | GridVoltLimit2High | u16 `0x200068b8` raw | `2645` | silent |
| HR 35 | GridVoltLimit2LowTime | u16 `0x200068ca` raw | `10` | silent |
| HR 36 | GridVoltLimit2HighTime | u16 `0x200068c4` raw | `100` | silent |
| HR 37 | GridVoltLimit3Low | u16 `0x200068c0` raw | `0` | silent |
| HR 38 | GridVoltLimit3High | u16 `0x200068ba` raw | `2760` | silent |
| HR 39 | GridVoltLimit3LowTime | u16 `0x200068cc` raw | `0` | silent |
| HR 40 | GridVoltLimit3HighTime | u16 `0x200068c6` raw | `8` | silent |
| HR 41 | GridVoltMovAvgHigh | not served (constant, no RAM read) | `0` | silent |
| HR 42 | GridFreqLimit1Low | u16 `0x200068d4` raw | `4700` | silent |
| HR 43 | GridFreqLimit1High | u16 `0x200068ce` raw | `5200` | silent |
| HR 44 | GridFreqLimit1LowTime | u16 `0x200068e0` raw | `10` | silent |
| HR 45 | GridFreqLimit1HighTime | u16 `0x200068da` raw | `215` | silent |
| HR 46 | GridFreqLimit2Low | u16 `0x200068d6` raw | `0` | silent |
| HR 47 | GridFreqLimit2High | u16 `0x200068d0` raw | `0` | silent |
| HR 48 | GridFreqLimit2LowTime | u16 `0x200068e2` raw | `0` | silent |
| HR 49 | GridFreqLimit2HighTime | u16 `0x200068dc` raw | `0` | silent |
| HR 50 | GridFreqLimit3Low | u16 `0x200068d8` raw | `0` | silent |
| HR 51 | GridFreqLimit3High | u16 `0x200068d2` raw | `0` | silent |
| HR 52 | GridFreqLimit3LowTime | u16 `0x200068e4` raw | `0` | silent |
| HR 53 | GridFreqLimit3HighTime | u16 `0x200068de` raw | `0` | silent |
| HR 54 | MaxQPercentForQV | not served (constant, no RAM read) | `0` | silent |
| HR 55 | V1L | not served (constant, no RAM read) | `0` | silent |
| HR 56 | V2L | not served (constant, no RAM read) | `0` | silent |
| HR 57 | V1H | not served (constant, no RAM read) | `0` | silent |
| HR 58 | V2H | not served (constant, no RAM read) | `0` | silent |
| HR 59 | ReactivePowerCMDType | byte `0x200068b3` raw | `0` | silent |
| HR 60 | ActivePowerPercentCMD | byte `0x200068ac` raw | `100` | silent |
| HR 61 | ReactivePowerPercentCMD | byte `0x200068ad` raw | `0` | silent |
| HR 62 | PFCMD | u16 `0x200068ee` raw | `1000` | silent |
