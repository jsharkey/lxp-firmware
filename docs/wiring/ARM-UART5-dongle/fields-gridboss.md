# GridBOSS register fields

**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py) from the
`## GridBOSS` section of every register file that has one. Do not edit by hand; edit the
owning file (last column) and regenerate.

⚠️ **Separate from [`fields.md`](fields.md) on purpose.** Many numbers mean something else on a
GridBOSS, so never apply an inverter's field to it, or the reverse. Firmware:
`IAAB-16xx_20250925_APP_preENC` ([`docs/62`](../../62-gridboss-iaab.md)). Ratings follow
[`provenance.md`](provenance.md); `n/a (inherited)` means the register is served but does
nothing on this device.

**Coverage:** 603 of the 603 served registers are documented here.
Not covered yet:

- **IR:** none
- **HR:** none

| reg | field | name | unit | scale | decimals | traced | confidence | range (default) | metadata source | file |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 0 | (unnamed) | always 0 | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 1 | Vgrid | Grid voltage, L1-L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 2 | Vups | Backup (UPS) output voltage, L1-L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 3 | Vgen | Generator voltage, L1-L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 4 | Vgrid_L1 | Grid voltage, L1 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 5 | Vgrid_L2 | Grid voltage, L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 6 | Vups_L1 | Backup (UPS) output voltage, L1 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 7 | Vups_L2 | Backup (UPS) output voltage, L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 8 | Vgen_L1 | Generator voltage, L1 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 9 | Vgen_L2 | Generator voltage, L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 10 | Igrid_L1 | Grid current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 11 | Igrid_L2 | Grid current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 12 | Iload_L1 | Non-backup load current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 13 | Iload_L2 | Non-backup load current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 14 | Igen_L1 | Generator current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 15 | Igen_L2 | Generator current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 16 | Iups_L1 | Backup load current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 17 | Iups_L2 | Backup load current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 18 | Iport1_L1 | Smart port 1 current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 19 | Iport1_L2 | Smart port 1 current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 20 | Iport2_L1 | Smart port 2 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 21 | Iport2_L2 | Smart port 2 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 22 | Iport3_L1 | Smart port 3 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 23 | Iport3_L2 | Smart port 3 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 24 | Iport4_L1 | Smart port 4 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 25 | Iport4_L2 | Smart port 4 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 26 | Pgrid_L1 | Grid power, L1 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 27 | Pgrid_L2 | Grid power, L2 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 28 | Pload_L1 | Non-backup load power, L1 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 29 | Pload_L2 | Non-backup load power, L2 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 30 | Pgen_L1 | Generator power, L1 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 31 | Pgen_L2 | Generator power, L2 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 32 | Pups_L1 | Backup load power, L1 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 33 | Pups_L2 | Backup load power, L2 | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 34 | Pport1_L1 | Smart port 1 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 35 | Pport1_L2 | Smart port 1 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 36 | Pport2_L1 | Smart port 2 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 37 | Pport2_L2 | Smart port 2 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 38 | Pport3_L1 | Smart port 3 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 39 | Pport3_L2 | Smart port 3 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 40 | Pport4_L1 | Smart port 4 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 41 | Pport4_L2 | Smart port 4 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 42 | Eload_day | Non-backup load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 44 | Eups_day | Backup load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 46 | Eexport_day | Grid export energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 48 | Eimport_day | Grid import energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 50 | Egen_day | Generator energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 52 | Eport1_load_day | Smart port 1 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 54 | Eport2_load_day | Smart port 2 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 56 | Eport3_load_day | Smart port 3 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 58 | Eport4_load_day | Smart port 4 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 60 | Eport1_ac_day | Smart port 1 AC-couple energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 62 | Eport2_ac_day | Smart port 2 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 64 | Eport3_ac_day | Smart port 3 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 66 | Eport4_ac_day | Smart port 4 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 68/69 | Eload_all | Non-backup load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 72/73 | Eups_all | Backup load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 76/77 | Eexport_all | Grid export energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 80/81 | Eimport_all | Grid import energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 84/85 | Egen_all | Generator energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 88/89 | Eport1_load_all | Smart port 1 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 92/93 | Eport2_load_all | Smart port 2 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 96/97 | Eport3_load_all | Smart port 3 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 100/101 | Eport4_load_all | Smart port 4 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 104/105 | Eport1_ac_all | Smart port 1 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 108/109 | Eport2_ac_all | Smart port 2 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 112/113 | Eport3_ac_all | Smart port 3 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 116/117 | Eport4_ac_all | Smart port 4 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 120 | (unnamed) | always 0 | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 121 | (unnamed) | always 0 | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 122/123 | FaultCode | Active faults | bits | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 124/125 | WarningCode | Active warnings | bits | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 126 | ACSource | Selected AC source | code | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 127 | FactoryTestResult | Factory-test progress | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 128 | Fpll | Phase-lock frequency | Hz | 0.01 | 2 | no | medium | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 129 | Fgrid | Grid frequency | Hz | 0.01 | 2 | no | high | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 130 | Fgen | Generator frequency | Hz | 0.01 | 2 | no | high | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 131 | SmartPortMode_input | Smart port modes (read-only copy) | bits | 1 | 0 | no | high | read-only | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| IR 500 | Port1RelayCount | Smart port 1 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 501 | Port2RelayCount | Smart port 2 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 502 | Port3RelayCount | Smart port 3 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 503 | Port4RelayCount | Smart port 4 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 504 | GridRelayCount | Grid relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 505 | GenRelayCount | Generator relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 506 | Port1TripCount | Smart port 1 trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 507 | Port2TripCount | Smart port 2 trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 508 | Port3TripCount | Smart port 3 trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 509 | Port4TripCount | Smart port 4 trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 510 | GridOCPCount | Grid port over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 511 | GenOCPCount | Generator over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 512 | NBLoadOCPCount | Non-backup load over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 513 | BackupOCPCount | Backup load over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 514 | Port1OpenReason | Smart port 1 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 515 | Port2OpenReason | Smart port 2 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 516 | Port3OpenReason | Smart port 3 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 517 | Port4OpenReason | Smart port 4 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 518 | GridOpenReason | Grid relay last opening | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 519 | GenOpenReason | Generator relay last opening | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 555-559 | (unnamed) | unused | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 560 | VlegA_imbalance | Leg voltage at the largest imbalance, first leg | — | — | — | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 561 | VlegB_imbalance | Leg voltage at the largest imbalance, second leg | — | — | — | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 562 | VlegA_max | Highest leg voltage, first leg | — | — | — | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 563 | VlegB_max | Highest leg voltage, second leg | — | — | — | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 564-566 | (unnamed) | unused | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 567 | PLLState | Phase-lock state | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 568 | GridLost | No grid | bool | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 569 | GenLost | No generator | bool | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 570 | GridFreqKnown | Grid frequency recognised | bool | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 571 | GenFreqKnown | Generator frequency recognised | bool | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 572 | ACSource_copy | Selected AC source | code | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 573 | VgridAvg | Average grid voltage | — | — | — | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 574 | GridIs60Hz | Grid is 60 Hz | bool | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 575 | GenIs60Hz | Generator is 60 Hz | bool | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 576 | GridFrequency_copy | Nominal frequency setting | enum | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 577 | InverterStatusWord | Status word from the inverters | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 bits 0-1 | ACSource_bits | Selected AC source | code | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 bit 10 | GridRelayOn | Grid relay closed | bool | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 bit 11 | GenRelayOn | Generator relay closed | bool | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 other bits | SystemBits | Other system state bits | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 579 bits 0-3 | PortRelayOn | Smart port relays closed | bits | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 579 bits 4-15 | SourceBits | Source state bits | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 580 | BatterySOC | Battery state of charge | % | 1 | 0 | no | high | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 581 | BatteryVoltage | Battery voltage | V | 0.1 | 1 | no | high | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 582 | PVPower | Total PV power | W | 1 | 0 | no | high | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 583 | ACCoupleRequest | AC-couple ports asked to be on | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 584 | PortRelayOn_copy | Copy of IR 579 | bits | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 585 | CommWaitBits | Inverter data still missing | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 586 | InverterModel_L | Inverter's model code, low word | — (hex) | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 587 | BatteryPermission | Battery charge and discharge permission | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 588 | GenWarmUpDone | Generator warm-up done | bool | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 589 | SettingsVersion | Settings layout version | — | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 590 | SamplesPerCycle | Samples per cycle in use | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 591 | SamplesPerCycle_grid | Samples per cycle, grid | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 592 | SamplesPerCycle_gen | Samples per cycle, generator | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 593 | SamplingTimer | Sampling timer | count | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 595 | ClockChipState | Clock chip state | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 596 | (unnamed) | constant | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 597 | UpdateReady | Update handshake done | bool | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 598 | UpdateState | Update state | code | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 599 | BusbarOverLimit | Busbar over its limit | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| HR 0 | Model (low word) | Model code, low word | hex | 1 | 0 | no | low | (0x0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b0-4 | GridDefaultSel | Grid-protection default | enum | — | — | no | low | Modbus 0-20 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b5-7 | PowerRatingCode | Power-rating code | — | — | — | no | — | Modbus 0-7 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b8-9 | BatteryType | Battery type | enum | — | — | no | — | Modbus 0-2 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b10-14 | LithiumType | Lithium battery brand | — | — | — | no | — | Modbus 0-31 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b10-14 | LeadAcidCapacity | Lead-acid capacity | — | — | — | no | — | Modbus 0-31 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b15 | ModelLow_b15 | Model code, bit 15 | — | — | — | no | — | Modbus 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 | Model (high word) | Model code, high word | hex | 1 | 0 | no | low | Modbus 0-65535 (0x0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b0 | AFCIPollEn | Meter or CT | — | — | — | no | — | Modbus 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b1-2 | MeterBrand | Meter brand | — | — | — | no | — | Modbus 0-3 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b3 | ModelHigh_b3 | Model code, bit 19 | — | — | — | no | low | Modbus 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b15 | ModelHigh_b15 | Model code, bit 31 | — | — | — | no | — | Modbus 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 2-6 | SN[0..9] | Serial number | ASCII | — | — | no | high | Modbus 0-65535 | HMI trace | [HR002_006-SN](HR002_006-SN.md) |
| HR 7/8 | FWCode[0..3] | Firmware family | ASCII | — | — | no | high | read-only | HMI trace | [HR007_008-FW-code](HR007_008-FW-code.md) |
| HR 9 b0-7 | Slave Ver | Safety CPU firmware version | — | 1 | 0 | no | n/a (unused) | read-only (0) | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 9 b8-15 | Com Ver | ARM firmware version | hex | 1 | 0 | no | medium | read-only (0x16) | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 10 b0-7 | Cntl Ver | DSP firmware version | — | 1 | 0 | no | n/a (unused) | read-only (0) | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 10 b8-15 | FWVer | Firmware version code | — | 1 | 0 | no | low | read-only (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 11 b0 | ResetSetting.EnergyRecordClr | Clear the energy counters | command | — | — | no | medium | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b1 | ResetSetting.AlltoDefault | Restore default settings | command | — | — | no | medium | write-only command | firmware trace | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b2 | ResetSetting.AdjRatioClr | Reset the correction coefficients | command | — | — | no | low | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b3 | ResetSetting.FaultRecordClr | Clear the fault record | command | — | — | no | low | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b4 | ResetSetting.MonitorData | Clear offline monitoring records | command | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b5 | ResetSetting.BMSChgSWOn | Turn on the BMS charge switch | command | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | Turn on the BMS discharge switch | command | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b7 | ResetSetting.InvReboot | Restart | command | — | — | no | medium | write-only command | HMI trace | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 b8-15 | ResetSetting.rsvd | Reserved | — | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 12 b0-7 | Time_Year | Clock: year | year | 1 | 0 | no | high | Modbus 19-255 (17) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 12 b8-15 | Time_Month | Clock: month | month | 1 | 0 | no | high | Modbus 1-12 (1) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 13 b0-7 | Time_Date | Clock: day | day | 1 | 0 | no | high | Modbus 1-31 (1) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 13 b8-15 | Time_Hour | Clock: hour | h | 1 | 0 | no | high | Modbus 0-23 (0) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 14 b0-7 | Time_Minute | Clock: minute | min | 1 | 0 | no | high | Modbus 0-59 (0) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 14 b8-15 | Time_Second | Clock: second | s | 1 | 0 | no | high | Modbus 0-59 (0) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 15 | Com Addr | Modbus address | — | 1 | 0 | no | medium | Modbus 0-150 (1) | HMI trace | [HR015-ComAddr](HR015-ComAddr.md) |
| HR 16 | Language | Display language | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR016-Language](HR016-Language.md) |
| HR 17 | (unnamed) | service flag | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 18 | FactoryTest | Factory test mode | enum | 1 | 0 | no | low | 0-10 (0) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 19 low | DeviceType | Device type | code | 1 | 0 | no | medium | read-only (50) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 19 high | BrandCode | Brand or region code | code | 0.5 | 0 | no | low | write 0-15 to HR 19 (0) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 20 bits 0-1 | SmartPort1Mode | Smart port 1 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | high | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 2-3 | SmartPort2Mode | Smart port 2 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | high | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 4-5 | SmartPort3Mode | Smart port 3 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | high | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 6-7 | SmartPort4Mode | Smart port 4 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | high | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 21 b0 | FuncEn.EPSEn | Off-grid (EPS) output | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | Over-frequency derating | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b2 | FuncEn.DRMSEn | Demand response (DRMS) | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b3 | FuncEn.LVRTEn | Low-voltage ride-through | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b4 | FuncEn.AntiIslandEn | Anti-islanding | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b5 | FuncEn.NeutralDetectEn | Neutral detection | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | Soft start on the grid | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b7 | FuncEn.ACChargeEn | AC charging | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | Seamless off-grid switching | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b9 | FuncEn.SetToStandby | Normal or standby | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b10 | FuncEn.ForcedDischgEn | Forced discharge | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b11 | FuncEn.ForcedChgEn | PV charge priority | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b12 | FuncEn.ISOEn | PV insulation check | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b13 | FuncEn.GFCIEn | Ground-fault detection | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b14 | FuncEn.DCIEn | DC-injection check | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 b15 | FuncEn.FeedInGridEn | Export to grid | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 22 | StartPVVolt | PV start voltage | — | — | — | no | n/a (inherited) | Modbus 1400-4500 (1400) | HMI trace | [HR022-StartPVVolt](HR022-StartPVVolt.md) |
| HR 23 | ConnectTime | Grid connect delay | — | — | — | no | n/a (inherited) | Modbus 0-600 (300) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR023_024-ConnectTime_ReconnectTime](HR023_024-ConnectTime_ReconnectTime.md) |
| HR 24 | ReconnectTime | Grid reconnect delay | s | 1 | 0 | no | high | Modbus 0-3600 (300) | HMI trace | [HR023_024-ConnectTime_ReconnectTime](HR023_024-ConnectTime_ReconnectTime.md) |
| HR 25 | GridVoltConnLow | Grid connect voltage, low | — | — | — | no | n/a (inherited) | Modbus 0-2399 (2200) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 26 | GridVoltConnHigh | Grid connect voltage, high | — | — | — | no | n/a (inherited) | Modbus 2401-3200 (2520) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 27 | GridFreqConnLow | Grid connect frequency, low | — | — | — | no | n/a (inherited) | Modbus 4500-5999 (5950) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 28 | GridFreqConnHigh | Grid connect frequency, high | — | — | — | no | n/a (inherited) | Modbus 5001-6700 (6010) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 29 | GridVoltLimit1Low | Grid under-voltage trip point, level 1 | V | 0.1 | 1 | no | medium | Modbus 1200-2399 (2112) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 30 | GridVoltLimit1High | Grid over-voltage trip point, level 1 | V | 0.1 | 1 | no | medium | Modbus 2401-2880 (2640) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 31 | GridVoltLimit1LowTime | Grid under-voltage trip time, level 1 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (2100) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 32 | GridVoltLimit1HighTime | Grid over-voltage trip time, level 1 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (1300) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 33 | GridVoltLimit2Low | Grid under-voltage trip point, level 2 | V | 0.1 | 1 | no | medium | Modbus 1200-2112 (1200) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 34 | GridVoltLimit2High | Grid over-voltage trip point, level 2 | V | 0.1 | 1 | no | medium | Modbus 2640-2880 (2880) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 35 | GridVoltLimit2LowTime | Grid under-voltage trip time, level 2 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (200) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 36 | GridVoltLimit2HighTime | Grid over-voltage trip time, level 2 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 37 | GridVoltLimit3Low | Grid under-voltage trip point, level 3 | V | 0.1 | 1 | no | medium | Modbus 0-1200 (1200) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 38 | GridVoltLimit3High | Grid over-voltage trip point, level 3 | V | 0.1 | 1 | no | medium | Modbus 2880-3200 (2880) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 39 | GridVoltLimit3LowTime | Grid under-voltage trip time, level 3 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (200) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 40 | GridVoltLimit3HighTime | Grid over-voltage trip time, level 3 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 41 | GridVoltMovAvgHigh | Grid over-voltage, moving average | V | 0.1 | 1 | no | medium | Modbus 2401-3200 (2640) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 42 | GridFreqLimit1Low | Grid under-frequency trip point, level 1 | Hz | 0.01 | 2 | no | medium | Modbus 5650-5999 (5850) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 43 | GridFreqLimit1High | Grid over-frequency trip point, level 1 | Hz | 0.01 | 2 | no | medium | Modbus 5001-6200 (6120) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 44 | GridFreqLimit1LowTime | Grid under-frequency trip time, level 1 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (30000) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 45 | GridFreqLimit1HighTime | Grid over-frequency trip time, level 1 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (30000) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 46 | GridFreqLimit2Low | Grid under-frequency trip point, level 2 | Hz | 0.01 | 2 | no | medium | Modbus 5650-5850 (5650) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 47 | GridFreqLimit2High | Grid over-frequency trip point, level 2 | Hz | 0.01 | 2 | no | medium | Modbus 6120-6200 (6200) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 48 | GridFreqLimit2LowTime | Grid under-frequency trip time, level 2 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 49 | GridFreqLimit2HighTime | Grid over-frequency trip time, level 2 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 50 | GridFreqLimit3Low | Grid under-frequency trip point, level 3 | Hz | 0.01 | 2 | no | medium | Modbus 4500-5650 (5650) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 51 | GridFreqLimit3High | Grid over-frequency trip point, level 3 | Hz | 0.01 | 2 | no | medium | Modbus 6200-6700 (6200) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 52 | GridFreqLimit3LowTime | Grid under-frequency trip time, level 3 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 53 | GridFreqLimit3HighTime | Grid over-frequency trip time, level 3 | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) | HMI trace | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 54 | MaxQPercentForQV | Q(V) curve, most reactive power | — | — | — | no | n/a (inherited) | Modbus 0-80 (44) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 55 | V1L | Q(V) curve, low voltage 1 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (2352) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 56 | V2L | Q(V) curve, low voltage 2 | — | — | — | no | n/a (inherited) | Modbus 0-2399 (2208) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 57 | V1H | Q(V) curve, high voltage 1 | — | — | — | no | n/a (inherited) | Modbus 0-3200 (2448) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 58 | V2H | Q(V) curve, high voltage 2 | — | — | — | no | n/a (inherited) | Modbus 2401-3200 (2592) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 59 | ReactivePowerCMDType | Reactive power mode | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 60 | ActivePowerPercentCMD | Active power limit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 61 | ReactivePowerPercentCMD | Reactive power setpoint | — | — | — | no | n/a (inherited) | Modbus 0-80, 100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 62 | PFCMD | Power factor setpoint | — | — | — | no | n/a (inherited) | Modbus 750-1000, 1750-2000 (1000) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 63 | PowerSoftStartSlope | Power soft-start rate | — | — | — | no | n/a (inherited) | Modbus 0-60000 (1000) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR063-PowerSoftStartSlope](HR063-PowerSoftStartSlope.md) |
| HR 64 | ChargePowerPercentCMD | Charge power limit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 65 | DischgPowerPercentCMD | Discharge power limit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 66 | ACChgPowerCMD | AC charge power | — | — | — | no | n/a (inherited) | Modbus 0-50 (50) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 67 | ACChgSOCLimit | AC charge stop SOC | — | — | — | no | n/a (inherited) | Modbus 1-100 (100) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 68 b0-7 | ACChgStartHour | AC charge window 1, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 68 b8-15 | ACChgStartMinute | AC charge window 1, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 69 b0-7 | ACChgEndHour | AC charge window 1, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 69 b8-15 | ACChgEndMinute | AC charge window 1, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 70 b0-7 | ACChgStartHour1 | AC charge window 2, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 70 b8-15 | ACChgStartMinute1 | AC charge window 2, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 71 b0-7 | ACChgEndHour1 | AC charge window 2, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 71 b8-15 | ACChgEndMinute1 | AC charge window 2, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 72 b0-7 | ACChgStartHour2 | AC charge window 3, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 72 b8-15 | ACChgStartMinute2 | AC charge window 3, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 73 b0-7 | ACChgEndHour2 | AC charge window 3, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 73 b8-15 | ACChgEndMinute2 | AC charge window 3, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 74 | ChgFirstPowerCMD | PV charge priority power | — | — | — | no | n/a (inherited) | Modbus 50-50 (50) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 75 | ChgFirstSOCLimit | PV charge priority stop SOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 76 b0-7 | ChgFirstStartHour | PV charge priority window 1, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 76 b8-15 | ChgFirstStartMinute | PV charge priority window 1, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 77 b0-7 | ChgFirstEndHour | PV charge priority window 1, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 77 b8-15 | ChgFirstEndMinute | PV charge priority window 1, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 78 b0-7 | ChgFirstStartHour1 | PV charge priority window 2, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 78 b8-15 | ChgFirstStartMinute1 | PV charge priority window 2, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 79 b0-7 | ChgFirstEndHour1 | PV charge priority window 2, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 79 b8-15 | ChgFirstEndMinute1 | PV charge priority window 2, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 80 b0-7 | ChgFirstStartHour2 | PV charge priority window 3, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 80 b8-15 | ChgFirstStartMinute2 | PV charge priority window 3, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 81 b0-7 | ChgFirstEndHour2 | PV charge priority window 3, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 81 b8-15 | ChgFirstEndMinute2 | PV charge priority window 3, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 82 | ForcedDischgPowerCMD | Forced discharge power | — | — | — | no | n/a (inherited) | Modbus 50-50 (50) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 83 | ForcedDischgSOCLimit | Forced discharge stop SOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 84 b0-7 | ForcedDischgStartHour | Forced discharge window 1, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 84 b8-15 | ForcedDischgStartMinute | Forced discharge window 1, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 85 b0-7 | ForcedDischgEndHour | Forced discharge window 1, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 85 b8-15 | ForcedDischgEndMinute | Forced discharge window 1, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 86 b0-7 | ForcedDischgStartHour1 | Forced discharge window 2, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 86 b8-15 | ForcedDischgStartMinute1 | Forced discharge window 2, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 87 b0-7 | ForcedDischgEndHour1 | Forced discharge window 2, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 87 b8-15 | ForcedDischgEndMinute1 | Forced discharge window 2, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 88 b0-7 | ForcedDischgStartHour2 | Forced discharge window 3, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 88 b8-15 | ForcedDischgStartMinute2 | Forced discharge window 3, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 89 b0-7 | ForcedDischgEndHour2 | Forced discharge window 3, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 89 b8-15 | ForcedDischgEndMinute2 | Forced discharge window 3, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 90 | EPSVoltageSet | Off-grid output voltage | — | — | — | no | n/a (inherited) | Modbus 202, 208, 220, 230, 240 (240) | HMI trace | [HR090_091-EPS-output](HR090_091-EPS-output.md) |
| HR 91 | EPSFreqSet | Off-grid output frequency | — | — | — | no | n/a (inherited) | Modbus 50, 60 (60) | HMI trace | [HR090_091-EPS-output](HR090_091-EPS-output.md) |
| HR 92 | LockInGridVForPFCurve | Power factor curve, lock-in voltage | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 93 | LockOutGridVForPFCurve | Power factor curve, lock-out voltage | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 94 | LockInPowerForQVCurve | Q(V) curve, lock-in power | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 95 | LockOutPowerForQVCurve | Q(V) curve, lock-out power | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 96 | DelayTimeForQVCurve | Q(V) curve, delay | — | — | — | no | n/a (inherited) | Modbus 0-65535 (5) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 97 | DelayTimeForOverFDerate | Over-frequency derating, delay | — | — | — | no | n/a (inherited) | Modbus 0-1000 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 98 | (unnamed) | unused word | — | — | — | no | n/a (inherited) | 0 only (0) | black-box test | [GB-HR098_123-leftover-settings](GB-HR098_123-leftover-settings.md) |
| HR 99 | ChargeVoltRef | Charge voltage | — | — | — | no | n/a (inherited) | Modbus 540-590 (550) | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 100 | CutVoltForDischg | Off-grid discharge cut-off voltage | — | — | — | no | n/a (inherited) | Modbus 400-400 (400) | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 101 | ChargeCurr | Charge current limit | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 102 | DischgCurr | Discharge current limit | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 103 | MaxBackFlow | Export (feed-in) power limit | — | — | — | no | n/a (inherited) | Modbus 0-255 (120) | HMI trace | [HR103-MaxBackFlow](HR103-MaxBackFlow.md) |
| HR 104 | DischgChgSWCMD | discharge/charge switch command | — | — | — | no | n/a (inherited) | 0 only (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR104-DischgChgSWCMD](HR104-DischgChgSWCMD.md) |
| HR 105 | EOD | On-grid end-of-discharge SOC | — | — | — | no | n/a (inherited) | 0-90 (10) | HMI trace | [HR105-EOD](HR105-EOD.md) |
| HR 106 | TemprLowerLimitDischg | Lead-acid discharge low-temperature limit | — | — | — | no | n/a (inherited) | 0-100, 32768-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 107 | TemprUpperLimitDischg | Lead-acid discharge high-temperature limit | — | — | — | no | n/a (inherited) | 300-32767 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 108 | TemprLowerLimitChg | Lead-acid charge low-temperature limit | — | — | — | no | n/a (inherited) | 0-100, 32768-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 109 | TemprUpperLimitChg | Lead-acid charge high-temperature limit | — | — | — | no | n/a (inherited) | 300-32767 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 110 bit 0 | FunctionEn1.ubPVGridOffEn | PV grid-off (battery-less off-grid) enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 1 | FunctionEn1.ubFastZeroExport | Fast zero-export enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 2 | FunctionEn1.ubMicroGridEn | Micro-grid enable | bool | — | — | no | high | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 3 | FunctionEn1.ubBatShared | Battery shared (parallel) enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 4 | FunctionEn1.ubChgLastEn | Charge-last enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bits 5-6 | FunctionEn1.CTSampleRatio | CT sample ratio (0 = 1/1000, 1 = 1/3000) | — | — | — | no | n/a (inherited) | 0-3 (1) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | Buzzer enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | Hybrid mode enable | — | — | — | no | n/a (inherited) | 0-1 (1) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bits 12-13 | FunctionEn1.PVCTSampleRatio | PV CT sample ratio (0 = 1/1000, 1 = 1/3000) | — | — | — | no | n/a (inherited) | 0-3 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | Green function (EPS idle power saving) enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | Battery ECO enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 111 | HistoryDays | Send stored history (command) | days | 1 | 0 | no | low | 0-90 (0) | firmware trace | [GB-HR098_123-leftover-settings](GB-HR098_123-leftover-settings.md) |
| HR 112 | SetSystemType | Parallel system type | — | — | — | no | n/a (inherited) | 17 only (17) | HMI trace | [HR112-SetSystemType](HR112-SetSystemType.md) |
| HR 113 | SetComposedPhase | Composed (output) phase in a parallel system | — | — | — | no | n/a (inherited) | 17 only (17) | HMI trace | [HR113-SetComposedPhase](HR113-SetComposedPhase.md) |
| HR 114 | ClearFunction | Clear parallel fault code (command) | — | — | — | no | n/a (inherited) | 0 only (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 115 | OVFDerateStartPoint | Over-frequency derate start | — | — | — | no | n/a (inherited) | 5001-6303 (6004) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 116 | PtoUserStartdischg | Grid import level to start battery discharge | — | — | — | no | n/a (inherited) | any word (0) | HMI trace | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 117 | (unnamed) | unused word | — | — | — | no | n/a (inherited) | 0 only (0) | black-box test | [GB-HR098_123-leftover-settings](GB-HR098_123-leftover-settings.md) |
| HR 118 | VbatStartDerating | Lead-acid discharge derate start voltage | — | — | — | no | n/a (inherited) | 400-529 (0) | HMI trace | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 119 | wCT_PowerOffset | CT power offset | — | — | — | no | n/a (inherited) | 0-9999, 55537-65535 (0) | HMI trace | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | Half-hour AC-charge start enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 b1-3 | stSysEnable.ACChargeType | AC charge based on | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) | HMI trace | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | Discharge control | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) | HMI trace | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 b6 | stSysEnable.OnGridEODType | On-grid end of discharge based on | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 b7 | stSysEnable.GenChargeType | Generator charge based on | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 121 | Q2_QV | Q(V) curve point 2 (bus-volt-high EE) | — | — | — | no | n/a (inherited) | 0-80 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR121_125-reactive-derate-eps](HR121_125-reactive-derate-eps.md) |
| HR 122 | (unnamed) | unused word | — | — | — | no | n/a (inherited) | any word (0) | black-box test | [GB-HR098_123-leftover-settings](GB-HR098_123-leftover-settings.md) |
| HR 123 | RegionFlags | Region and service flags | bits | 1 | 0 | no | low | writes ignored (1) | firmware trace | [GB-HR098_123-leftover-settings](GB-HR098_123-leftover-settings.md) |
| HR 124 | OVFDerateEndPoint | Over-frequency derate end | — | — | — | no | n/a (inherited) | 6005-6700 (6304) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR121_125-reactive-derate-eps](HR121_125-reactive-derate-eps.md) |
| HR 125 | SOCLowLimitForEPSDischg | Off-grid discharge cut-off SOC | — | — | — | no | n/a (inherited) | 0-10 (0) | HMI trace | [HR121_125-reactive-derate-eps](HR121_125-reactive-derate-eps.md) |
| HR 126 | OptimalChg_DisChg.Time0-Time7 | half-hour charge/discharge marks 00:00-04:00 (2 bits/slot) | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | half-hour charge/discharge marks 04:00-08:00 (2 bits/slot) | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | half-hour charge/discharge marks 08:00-12:00 (2 bits/slot) | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | half-hour charge/discharge marks 12:00-16:00 (2 bits/slot) | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | half-hour charge/discharge marks 16:00-20:00 (2 bits/slot) | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | half-hour charge/discharge marks 20:00-00:00 (2 bits/slot) | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 132 (byte order unstated) | BatCellVoltLow | Battery cell voltage lower limit | — | — | — | no | n/a (inherited) | 0 only (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 132 (byte order unstated) | BatCellVoltHigh | Battery cell voltage upper limit | — | — | — | no | n/a (inherited) | 0 only (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 133 low byte (inferred) | BatCellSerialNum | Battery cells in series | — | — | — | no | n/a (inherited) | low byte 0-200 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 133 high byte (inferred) | BatCellParaNum | Battery cells in parallel | — | — | — | no | n/a (inherited) | low byte 0-200 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 134 | UVFDerateStartPoint | Under-frequency derate start | — | — | — | no | n/a (inherited) | 5696-6000 (5996) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 135 | UVFDerateEndPoint | Under-frequency derate end | — | — | — | no | n/a (inherited) | 0-5996 (5696) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 136 | OVFDerateRatio | Frequency derate slope | — | — | — | no | n/a (inherited) | 0-100 (20) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 137 | SpecLoadCompensate | Special-load compensation max | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 138 | ChargePowerPercentCMD | Charge power percent | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 139 | DischgPowerPercentCMD | Discharge power percent | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 140 | ACChgPowerCMD | AC-charge power percent | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 141 | ChgFirstPowerCMD | Charge-first power percent | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 142 | ForcedDischgPowerCMD | Forced-discharge power percent | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 143 | ActivePowerPercentCMD | Active power percent | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 144 | FloatChargeVolt | Float voltage | — | — | — | no | n/a (inherited) | Modbus 500-550 (540) | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 158 | ACChgStartVolt | AC charge start battery voltage | — | — | — | no | n/a (inherited) | raised to 385 or more at start | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 159 | ACChgEndVolt | AC charge end battery voltage | — | — | — | no | n/a (inherited) | 480-590 (0) | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 160 | ACChgStartSOC | AC charge start SOC | — | — | — | no | n/a (inherited) | 5-90 | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 161 | ACChgEndSOC | AC charge end SOC | — | — | — | no | n/a (not served) | — | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 166 | BatLowtoUtilityVoltage | battery-low-to-utility voltage | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 167 | BatLowtoUtilitySOC | battery-low-to-utility SOC | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 168 | ACChgBatCurrent | AC charge battery current | — | — | — | no | n/a (not served) | — | HMI trace | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 169 | OngridEOD_Voltage | on-grid EOD voltage | — | — | — | no | n/a (inherited) | 400-560 (0) | HMI trace | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 170 | (unnamed) | relay-override command word | bits | — | — | no | low | any word (0) | firmware trace | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 171 | SOCCurve_BatVolt1 | SOC curve battery voltage 1 | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 172 | SOCCurve_BatVolt2 | SOC curve battery voltage 2 | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 173 | SOCCurve_SOC1 | SOC curve SOC 1 | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 174 | SOCCurve_SOC2 | SOC curve SOC 2 | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 175 | SOCCurve_InnerResistance | battery inner resistance | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 176 | MaxGridInputPower | Max grid input power | — | — | — | no | n/a (inherited) | any word (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 177 | GenRatePower | Max generator input power | kW | 0.1 | 1 | no | high | 0-255 | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 lo bit 0 | Fan1Slope | Fan 1 slope enable | — | — | — | no | n/a (not served) | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | Fan 1 max speed | — | — | — | no | n/a (not served) | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 hi bit 0 | Fan2Slope | Fan 2 slope enable | — | — | — | no | n/a (not served) | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | Fan 2 max speed | — | — | — | no | n/a (not served) | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b0 | ACCTDirection | AC CT direction reversed | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b1 | PVCTDirection | PV CT direction | — | — | — | no | n/a (inherited) | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b2 | AFCIAlarmClr | PV arc fault clear (write 1 to clear) | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b3 | BatWakeupEn | battery wake-up enable | — | — | — | no | n/a (inherited) | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b4 | VoltWattEn | volt-watt enable | — | — | — | no | n/a (inherited) | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b5 | TriptimeUnit | trip-time unit | enum | — | — | no | medium | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b6 | ActPowerCMDEn | active-power command enable | — | — | — | no | n/a (inherited) | 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b7 | GridPeakShavingEn | Grid peak-shaving enable (18kPV) | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b8 | GenBoostEn | Generator boost enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b9 | ACChgOperatingMode | AC-charge control by (0 SOC, 1 battery voltage) (18kPV) | enum | — | — | no | high | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b10 | DischgOperatingMode | Discharge control by (0 SOC, 1 battery voltage) (18kPV) | enum | — | — | no | high | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b11 | ACCoupleEn | AC couple enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b12 | PVArcEn | PV arc (AFCI) enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b13 | SmartLoadEn | Smart load enable | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b14 | RSDDisable | Rapid shutdown **disable** (0 = RSD enabled) | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b15 | GridAlwaysOn | Smart-load port grid always on | — | — | — | no | n/a (inherited) | 0-1 (0) | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 180 | AFCIArcThreshold | AFCI arc threshold | — | — | — | no | n/a (inherited) | any word (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 181 | VoltWatt_V1 | volt-watt V1 | — | — | — | no | n/a (inherited) | 2520-2616 (2544) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 182 | VoltWatt_V2 | volt-watt V2 | — | — | — | no | n/a (inherited) | 2568-2640 (2640) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 183 | VoltWatt_DelayTime | volt-watt delay | — | — | — | no | n/a (inherited) | any word (10) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 184 | VoltWatt_P2 | volt-watt P2 | — | — | — | no | n/a (inherited) | 0-200 (20) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 185 | Vref_QV | Q(V) reference voltage | — | — | — | no | n/a (inherited) | any word (2400) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 186 | Vref_filtertime | Q(V) reference filter time | — | — | — | no | n/a (inherited) | 0-8000 (300) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 187 | Q3_QV | Q(V) Q3 | — | — | — | no | n/a (inherited) | 0-80 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 188 | Q4_QV | Q(V) Q4 | — | — | — | no | n/a (inherited) | 0-80 (44) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 189 | P1_QP | Q(P) P1 | — | — | — | no | n/a (inherited) | 0-100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 190 | P2_QP | Q(P) P2 | — | — | — | no | n/a (inherited) | 0-100 (50) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 191 | P3_QP | Q(P) P3 | — | — | — | no | n/a (inherited) | 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 192 | P4_QP | Q(P) P4 | — | — | — | no | n/a (inherited) | 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 193 | UVFIncreaseRatio | under-frequency loading slope | — | — | — | no | n/a (inherited) | 0-100 (20) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 194 | GenChgStartVolt | generator charge start battery voltage | V | 0.1 | 1 | no | high | 400-570, below HR 195 | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 195 | GenChgEndVolt | generator charge end battery voltage | V | 0.1 | 1 | no | high | 420-590, above HR 194 | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 196 | GenChgStartSOC | generator charge start battery SOC | % | 1 | 0 | no | high | 0-95, below HR 197 | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 197 | GenChgEndSOC | generator charge end battery SOC | % | 1 | 0 | no | high | 5-100, above HR 196 | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 198 | MaxGenChgBatCurr | generator charge battery current | A | 1 | 0 | no | high | 0-4000 | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 199-200 | — | not served | — | — | — | no | n/a (not served) | — | firmware trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 201 | PVChgFirstStopVolt | PV-charge-first stop voltage | — | — | — | no | n/a (inherited) | 480-590 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 202 | ForcedDischgStopVolt | Forced-discharge stop voltage (18kPV) | — | — | — | no | n/a (inherited) | 400-560 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 203 | GridRegulation | Grid regulation / safety standard (18kPV) | enum | — | — | no | low | 0-2, 5, 6 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 204 | BatCapacityMirror | battery capacity (mirror of HR 147) | — | — | — | no | n/a (inherited) | 50-850 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 205 | GridType | Grid type (18kPV) | enum | — | — | no | low | 0-1 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 206 | PeakShavingPower1 | Grid peak-shaving power 1 (18kPV) | — | — | — | no | n/a (inherited) | 0 only (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 207 | PeakShavingStartSOC1 | Peak-shaving start SOC 1 (18kPV) | — | — | — | no | n/a (inherited) | 11-100 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 208 | PeakShavingStartVolt1 | Peak-shaving start voltage 1 (18kPV) | — | — | — | no | n/a (inherited) | 400-590 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 209 | PeakShavingT1Start | Peak-shaving window 1 start (lo hour, hi minute) (18kPV) | — | — | — | no | n/a (inherited) | hour 0-23, minute 0-59 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 210 | PeakShavingT1End | Peak-shaving window 1 end (lo hour, hi minute) (18kPV) | — | — | — | no | n/a (inherited) | hour 0-23, minute 0-59 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 211 | PeakShavingT2Start | Peak-shaving window 2 start (lo hour, hi minute) (18kPV) | — | — | — | no | n/a (inherited) | hour 0-23, minute 0-59 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 212 | PeakShavingT2End | Peak-shaving window 2 end (lo hour, hi minute) (18kPV) | — | — | — | no | n/a (inherited) | hour 0-23, minute 0-59 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | — | — | — | no | n/a (inherited) | 400-590 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | — | — | — | no | n/a (inherited) | 0 only (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | — | — | — | no | n/a (inherited) | 5-100 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | — | — | — | no | n/a (inherited) | 0 only (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | — | — | — | no | n/a (inherited) | 0-255 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 218 | PeakShavingStartSOC2 | Peak-shaving start SOC 2 (18kPV) | — | — | — | no | n/a (inherited) | 11-100 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 219 | PeakShavingStartVolt2 | Peak-shaving start voltage 2 (18kPV) | — | — | — | no | n/a (inherited) | 400-590 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | — | — | — | no | n/a (inherited) | 0 only (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | — | — | — | no | n/a (inherited) | 0-100 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | — | — | — | no | n/a (inherited) | 0 only (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | — | — | — | no | n/a (inherited) | 0-590 (0) | HMI trace | [HR199_223-beyond-spec](HR199_223-beyond-spec.md) |
| HR 224 bit 0 | GenSOCVoltEnable | Generator start by SOC or voltage | bool | 1 | 0 | no | high | 0-1 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 225 | GenRemoteStart | Generator remote start | bool | 1 | 0 | no | high | 0-1 (0); write also takes any word, low byte kept | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 226 | GenWarmUpTime | Generator warm-up time | s | 1 | 0 | no | high | 30-600 (120) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 227 | GenCoolDownTime | Generator cool-down time | s | 1 | 0 | no | high name, medium unit | 30-600 (120) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 228 | GenRemoteOffTime | Generator remote auto turn-off time | min | 1 | 0 | no | high | 5-30 (20) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 0-3 | SmartLoadEnable | Smart load enable (ports 1-4) | bits | 1 | 0 | no | high | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 4-7 | SmartLoadGridAlwaysOn | Smart load on whenever grid is present (ports 1-4) | bits | 1 | 0 | no | high | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 8-11 | ACCoupleEnable | AC couple enable (ports 1-4) | bits | 1 | 0 | no | high | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 12-15 | SheddingEnable | Smart load shedding mode (ports 1-4) | bits | 1 | 0 | no | high | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 230-233 lo | SmartLoadStartSOC | Smart load start SOC (ports 1-4) | % | 1 | 0 | no | high | end + 5 to 100 (90) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 230-233 hi | SmartLoadEndSOC | Smart load end SOC (ports 1-4) | % | 1 | 0 | no | high | 0 to start − 5 (60) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 234, 236, 238, 240 | SmartLoadStartVolt | Smart load start voltage (ports 1-4) | V | 0.1 | 1 | no | high | end + 20 to 590 (540) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 235, 237, 239, 241 | SmartLoadEndVolt | Smart load end voltage (ports 1-4) | V | 0.1 | 1 | no | high | 400 to start − 20 (480) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 242-245 lo | ACCoupleStartSOC | AC couple start SOC (ports 1-4) | % | 1 | 0 | no | high | 0 to end − 5 (50) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 242-245 hi | ACCoupleEndSOC | AC couple end SOC (ports 1-4) | % | 1 | 0 | no | high | start + 5 to 255 (90) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 246, 248, 250, 252 | ACCoupleStartVolt | AC couple start voltage (ports 1-4) | V | 0.1 | 1 | no | high | 400 to end − 20 (500) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 247, 249, 251, 253 | ACCoupleEndVolt | AC couple end voltage (ports 1-4) | V | 0.1 | 1 | no | high | start + 20 to 590 (540) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 254-257 | SheddingStartPVPower | Shedding start PV power (ports 1-4) | kW | 0.1 | 1 | no | high | 0-255 (0); write also takes any word, low byte kept | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 258-261 lo | SheddingStartSOC | Shedding start SOC (ports 1-4) | % | 1 | 0 | no | high | end + 5 to 100 (90) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 258-261 hi | SheddingEndSOC | Shedding end SOC (ports 1-4) | % | 1 | 0 | no | high | 0 to start − 5 (60) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 262, 264, 266, 268 | SheddingStartVolt | Shedding start voltage (ports 1-4) | V | 0.1 | 1 | no | high | end + 20 to 590 (540) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 263, 265, 267, 269 | SheddingEndVolt | Shedding end voltage (ports 1-4) | V | 0.1 | 1 | no | high | 400 to start − 20 (480) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 270-275 | SmartLoad1Windows | Smart load port 1 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 276-281 | SmartLoad2Windows | Smart load port 2 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 282-287 | SmartLoad3Windows | Smart load port 3 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 288-293 | SmartLoad4Windows | Smart load port 4 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 294-299 | ACCouple1Windows | AC couple port 1 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 300-305 | ACCouple2Windows | AC couple port 2 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 306-311 | ACCouple3Windows | AC couple port 3 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 312-317 | ACCouple4Windows | AC couple port 4 time windows (lo hour, hi minute) | hh:mm | — | — | no | high | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 318 | GridFrequency | Nominal grid frequency (0 50 Hz, 1 60 Hz) | enum | 1 | 0 | no | low | 0-1 (1) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 319 | (unknown) | settings word `+0xF6` | — | — | — | no | n/a (inherited) | any word (0) | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 320 | RestartRequest | Save and restart (command) | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 321 | BusbarRating | Busbar current rating | A | 1 | 0 | no | high | 50-5000 (240) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 322 | PendingSaveMask | Settings waiting to be saved | bits | 1 | 0 | no | low | writes ignored (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2000 | (unnamed) | unused word | — | — | — | no | — | writes refused (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2001 | (unnamed) | unused word | — | — | — | no | — | writes refused (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | bits | 1 | 0 | no | high | as HR 20 | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 2003-2098 | SmartPort_alias | Second address of HR 224-319 | — | — | — | no | medium | as HR 224-319 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2099 | BusbarRating_alias | Second address of HR 321 | A | 1 | 0 | no | high | as HR 321 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2100 | RestartRequest_alias | Second address of HR 320 | bool | 1 | 0 | no | low | as HR 320 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2101 bit 0 | BusbarProtectionEn | Busbar (NEC) protection enable | bool | 1 | 0 | no | medium | 0-1 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2101 bits 1-4 | SmartLoadBySOCVolt | Smart load based on SOC/Volt (ports 1-4) | bits | 1 | 0 | no | high | 0-15 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2101 bits 5-8 | SmartLoadByTimeAndSOCVolt | Smart load based on Time + SOC/Volt (ports 1-4) | bits | 1 | 0 | no | high | 0-15 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2102 bit 0 | InverterCommBypass | Run without inverter data | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2102 bit 1 | GridWarningOff | Hide grid warnings | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2103 | ShedPriority | Smart-load shedding order | bits | 1 | 0 | no | low | ranks must all differ (0x3210) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2104 | ShedPowerLimit | Smart-load total power limit | kW | 0.1 | 1 | no | medium | 10-65535 (800) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2105 | LastSave_YearMonth | Last save: year, month | — | — | — | no | low | writes ignored (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2106 | LastSave_DayHour | Last save: day, hour | — | — | — | no | low | writes ignored (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2107 | LastSave_MinuteSecond | Last save: minute, second | — | — | — | no | low | writes ignored (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 4097-4121 | CalibVI | Voltage and current calibration | — | — | — | no | low | read: 922-1229 (1024) | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4122-4137 | CalibPower | Power calibration | — | — | — | no | low | read: 922-1229 (1024) | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4500 | ManualOutputs | Manual output control | bool | 1 | 0 | no | low | 0-1 (0) | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4501 | GridRelay | Grid relay | bool | 1 | 0 | no | low | 0-1; needs HR 4500 = 1 | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4502 | GenRelay | Generator relay | bool | 1 | 0 | no | low | 0-1; needs HR 4500 = 1 | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4503-4506 | PortRelay | Smart port relays (ports 1-4) | bool | 1 | 0 | no | low | 0-1; needs HR 4500 = 1 | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4507 | RestartManual | Save and restart (command) | — | — | — | no | low | 1; needs HR 4500 = 1 | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4508 | GenStartOutput | Generator start output | bool | 1 | 0 | no | low | 0-1; needs HR 4500 = 1 | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
| HR 4509 | OutputD6 | (unknown output) | bool | 1 | 0 | no | low | 0-1; needs HR 4500 = 1 | black-box test | [GB-HR4097_4509-calibration-service](GB-HR4097_4509-calibration-service.md) |
