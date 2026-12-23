# Fault and warning codes

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

What each bit of a status word means on each model. **Bold** is rated high or very high there; the others show their rating.
A `·` is a bit that model doesn't use, or uses only as a placeholder. The evidence is in
[`IR060_063`](../IR060_063-FaultCode_WarningCode.md).

## Active faults (`FaultCode`)

| bit | 12000XP | 18kPV | XR 60 |
|---|---|---|---|
| 0 | **Internal communication fault 1** | **Internal communication fault 1** | Internal communication fault 1 (medium) |
| 1 | **Model fault** | **Model fault** | Model fault (medium) |
| 2 | Battery-on MOSFET failure (medium) | · | · |
| 3 | **CT fail** | · | · |
| 4 | · | Fault A (medium) | · |
| 5 | · | Fault B (medium) | · |
| 6 | · | Fault C (medium) | · |
| 7 | · | Fault D (medium) | · |
| 8 | **Parallel communication fault** | **Parallel communication fault** | Parallel communication fault (medium) |
| 9 | **No master** | **No master** | No master (medium) |
| 10 | **Multiple masters** | **Parallel rating difference** | Parallel rating difference (medium) |
| 11 | AC input inconsistent in parallel (medium) | Parallel spec difference (conflict) | Parallel grid settings differ (low) |
| 12 | **EPS short circuit** | **EPS short circuit** | EPS short circuit (medium) |
| 13 | **EPS reverse power** | **EPS reverse power** | EPS reverse power (low) |
| 14 | **Bus short circuit** | **Bus short circuit** | Bus short circuit (medium) |
| 15 | **Parallel phase error** | **Parallel phase error** | Parallel phase error (medium) |
| 16 | **Relay fault** | **Relay fault** | Relay fault (medium) |
| 17 | **Internal communication fault 2** | **Internal communication fault 2** | Internal communication fault 2 (medium) |
| 18 | **Internal communication fault 3** | **Internal communication fault 3** | Internal communication fault 3 (medium) |
| 19 | **Bus voltage too high** | **Bus voltage too high** | Bus voltage too high (medium) |
| 20 | **Load connection fault** | **Load connection fault** | Load connection fault (medium) |
| 21 | **PV voltage too high** | **PV voltage too high** | PV voltage too high (medium) |
| 22 | **Hardware over-current** | **Hardware over-current** | Hardware over-current (medium) |
| 23 | **Neutral fault** | **Neutral fault** | Neutral fault (medium) |
| 24 | **PV short circuit** | **PV short circuit** | PV short circuit (medium) |
| 25 | **Temperature over range** | **Temperature over range** | Temperature over range (medium) |
| 26 | **Internal fault** | **Bus sample fault** | Bus sample fault (medium) |
| 27 | Inconsistent (medium) | **Inconsistent** | Inconsistent (medium) |
| 28 | **Sync signal lost** | **Para Gen in accord** | Parallel units disagree (low) |
| 29 | **Sync trigger lost** | **Para sync loss** | Para sync loss (medium) |
| 30 | · | GridBOSS breaker open (medium) | GridBOSS voltage too high (low) |
| 31 | **Internal communication fault 4** | **Internal communication fault 4** | Internal communication fault 4 (medium) |

## Active warnings (`WarningCode`)

| bit | 12000XP | 18kPV | XR 60 |
|---|---|---|---|
| 0 | **Battery communication failure** | **Battery communication failure** | Battery communication failure (medium) |
| 1 | **AFCI communication failure** | **AFCI communication failure** | AFCI communication failure (medium) |
| 2 | **AFCI high** | **AFCI high** | AFCI high (medium) |
| 3 | **Meter communication failure** | **Meter communication failure** | Meter communication failure (medium) |
| 4 | **Battery fault** | **Battery fault** | Battery fault (medium) |
| 5 | Auto test failed (medium) | Auto test failed (medium) | Auto test failed (low) |
| 6 | **RSD active** | **RSD active** | RSD active (medium) |
| 7 | LCD communication failure (conflict) | **LCD communication failure** | RS485 device silent (low) |
| 8 | **Firmware mismatch** | **Firmware mismatch** | Firmware mismatch (medium) |
| 9 | **Fan stuck** | **Fan stuck** | Fan stuck (medium) |
| 10 | · | AC overload (medium) | · |
| 11 | Parallel number out of range (conflict) | Parallel number out of range (low) | · |
| 12 | Battery-on MOSFET (medium) | **Parallel phase loss** | Parallel phase loss (low) |
| 13 | **Over temperature** | **Parallel no BM set** | Parallel no BM set (medium) |
| 14 | Multiple masters in parallel (conflict) | **Parallel multiple BM set** | Parallel multiple BM set (medium) |
| 15 | **Battery reversed** | Battery reversed (medium) | Battery reversed (low) |
| 16 | No AC (medium) | No AC (medium) | No AC (medium) |
| 17 | **AC voltage out of range** | AC voltage out of range (medium) | AC voltage out of range (medium) |
| 18 | **AC frequency out of range** | AC frequency out of range (medium) | AC frequency out of range (medium) |
| 19 | AC inconsistent in parallel (conflict) | Trip by auto test failure (medium) | Unknown (low) |
| 20 | **PV isolation low** | PV isolation low (medium) | PV isolation low (medium) |
| 21 | Leakage current high (medium) | **Trip by GFCI high** | Leakage current high (medium) |
| 22 | **DC injection high** | **DC injection high** | DC injection high (medium) |
| 23 | PV short circuit (medium) | **PV short circuit** | PV short circuit (medium) |
| 24 | GFCI module fault (medium) | **GFCI module fault** | GFCI module fault (medium) |
| 25 | **Battery voltage high** | **Battery voltage high** | Battery voltage high (medium) |
| 26 | **Battery voltage low** | **Battery voltage low** | Battery voltage low (medium) |
| 27 | **Battery open** | **Battery open** | Battery open (medium) |
| 28 | **Inverter overload** | **Inverter overload** | Inverter overload (medium) |
| 29 | **Inverter voltage high** | **Inverter voltage high** | Inverter voltage high (medium) |
| 30 | Meter reversed (medium) | GridBOSS communication failure (conflict) | Meter reversed (medium) |
| 31 | **Inverter DC voltage high** | **Inverter DC voltage high** | Inverter DC voltage high (low) |
