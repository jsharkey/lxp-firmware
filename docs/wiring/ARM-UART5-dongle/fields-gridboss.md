# GridBOSS register fields

**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py) from the
`## GridBOSS` section of every register file that has one. Do not edit by hand; edit the
owning file (last column) and regenerate.

⚠️ **Separate from [`fields.md`](fields.md) on purpose.** Many numbers mean something else on a
GridBOSS, so never apply an inverter's field to it, or the reverse. Firmware:
`IAAB-16xx_20250925_APP_preENC` ([`docs/62`](../../62-gridboss-iaab.md)). Ratings follow
[`provenance.md`](provenance.md); `n/a (inherited)` means the register is served but does
nothing on this device.

**Coverage:** 386 of the 594 served registers are documented here.
Not covered yet:

- **IR:** none
- **HR:** 22-136, 144, 158-160, 169-170, 176-177, 179-198, 201-223, 4097-4137, 4500

| reg | field | name | unit | scale | decimals | traced | confidence | range (default) | metadata source | file |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 0 | (unnamed) | always 0 | — | — | — | no | n/a (unused) | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 1 | Vgrid | Grid voltage, L1-L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 2 | Vups | Backup (UPS) output voltage, L1-L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 3 | Vgen | Generator voltage, L1-L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 4 | Vgrid_L1 | Grid voltage, L1 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 5 | Vgrid_L2 | Grid voltage, L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 6 | Vups_L1 | Backup (UPS) output voltage, L1 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 7 | Vups_L2 | Backup (UPS) output voltage, L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 8 | Vgen_L1 | Generator voltage, L1 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 9 | Vgen_L2 | Generator voltage, L2 | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 10 | Igrid_L1 | Grid current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 11 | Igrid_L2 | Grid current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 12 | Iload_L1 | Non-backup load current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 13 | Iload_L2 | Non-backup load current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 14 | Igen_L1 | Generator current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 15 | Igen_L2 | Generator current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 16 | Iups_L1 | Backup load current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 17 | Iups_L2 | Backup load current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 18 | Iport1_L1 | Smart port 1 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 19 | Iport1_L2 | Smart port 1 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 20 | Iport2_L1 | Smart port 2 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 21 | Iport2_L2 | Smart port 2 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 22 | Iport3_L1 | Smart port 3 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 23 | Iport3_L2 | Smart port 3 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 24 | Iport4_L1 | Smart port 4 current, L1 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 25 | Iport4_L2 | Smart port 4 current, L2 | A | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR001_025-voltages-currents](GB-IR001_025-voltages-currents.md) |
| IR 26 | Pgrid_L1 | Grid power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 27 | Pgrid_L2 | Grid power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 28 | Pload_L1 | Non-backup load power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 29 | Pload_L2 | Non-backup load power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 30 | Pgen_L1 | Generator power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 31 | Pgen_L2 | Generator power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 32 | Pups_L1 | Backup load power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 33 | Pups_L2 | Backup load power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 34 | Pport1_L1 | Smart port 1 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 35 | Pport1_L2 | Smart port 1 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 36 | Pport2_L1 | Smart port 2 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 37 | Pport2_L2 | Smart port 2 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 38 | Pport3_L1 | Smart port 3 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 39 | Pport3_L2 | Smart port 3 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 40 | Pport4_L1 | Smart port 4 power, L1 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 41 | Pport4_L2 | Smart port 4 power, L2 | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR026_041-powers](GB-IR026_041-powers.md) |
| IR 42 | Eload_day | Non-backup load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 44 | Eups_day | Backup load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 46 | Eexport_day | Grid export energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 48 | Eimport_day | Grid import energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 50 | Egen_day | Generator energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 52 | Eport1_load_day | Smart port 1 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 54 | Eport2_load_day | Smart port 2 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 56 | Eport3_load_day | Smart port 3 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 58 | Eport4_load_day | Smart port 4 smart-load energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 60 | Eport1_ac_day | Smart port 1 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 62 | Eport2_ac_day | Smart port 2 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 64 | Eport3_ac_day | Smart port 3 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 66 | Eport4_ac_day | Smart port 4 AC-couple energy today | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 68/69 | Eload_all | Non-backup load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 72/73 | Eups_all | Backup load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 76/77 | Eexport_all | Grid export energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 80/81 | Eimport_all | Grid import energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 84/85 | Egen_all | Generator energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 88/89 | Eport1_load_all | Smart port 1 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 92/93 | Eport2_load_all | Smart port 2 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 96/97 | Eport3_load_all | Smart port 3 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 100/101 | Eport4_load_all | Smart port 4 smart-load energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
| IR 104/105 | Eport1_ac_all | Smart port 1 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR042_119-energy](GB-IR042_119-energy.md) |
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
| IR 129 | Fgrid | Grid frequency | Hz | 0.01 | 2 | no | medium | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 130 | Fgen | Generator frequency | Hz | 0.01 | 2 | no | medium | read-only | firmware trace | [GB-IR120_130-status-frequency](GB-IR120_130-status-frequency.md) |
| IR 131 | SmartPortMode_input | Smart port modes (read-only copy) | bits | 1 | 0 | no | medium | read-only | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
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
| IR 577 | InverterStatusWord | Status word from the inverter | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 bits 0-1 | ACSource_bits | Selected AC source | code | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 bit 10 | GridRelayOn | Grid relay closed | bool | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 bit 11 | GenRelayOn | Generator relay closed | bool | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 578 other bits | SystemBits | Other system state bits | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 579 bits 0-3 | PortRelayOn | Smart port relays closed | bits | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 579 bits 4-15 | SourceBits | Source state bits | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 580 | BatterySOC | Battery state of charge | % | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 581 | BatteryVoltage | Battery voltage | V | 0.1 | 1 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 582 | PVPower | Total PV power | W | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 583 | ACCoupleRequest | AC-couple ports asked to be on | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 584 | PortRelayOn_copy | Copy of IR 579 | bits | 1 | 0 | no | medium | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 585 | CommWaitBits | Inverter data still missing | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 586 | InverterWord1 | Word from the inverter | — | — | — | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
| IR 587 | InverterBits2 | Bits from the inverters | bits | 1 | 0 | no | low | read-only | firmware trace | [GB-IR500_599-diagnostics](GB-IR500_599-diagnostics.md) |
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
| HR 0 | Model (low word) | model code, low word | — (hex) | 1 | 0 | no | low | writable, bits 8-9 not 3 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b0-4 | GridDefaultSel | grid-protection default selector | enum | — | — | no | low | 0-20, or 0-4 with HR 1 b3 set (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b5-7 | PowerRatingCode | power-rating code | — | — | — | no | — | 0-7 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b8-9 | BatteryType | battery type | enum | — | — | no | — | 0-2 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b10-14 | LithiumType | lithium battery brand preset | — | — | — | no | — | 0-31 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b10-14 | LeadAcidCapacity | lead-acid capacity choice (when Battery Type = lead-acid) | — | — | — | no | — | 0-31 (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 0 b15 | — | — | — | — | — | no | — | 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 | Model (high word) | model code, high word | — (hex) | 1 | 0 | no | low | any value (0) | HMI trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b0 | AFCIPollEn | UART4 AFCI-board poll (factory label `Measurement`) | — | — | — | no | — | 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b1-2 | — | — | — | — | — | no | — | 0-3 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b3 | — | — | — | — | — | no | low | 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 1 b15 | — | — | — | — | — | no | — | 0-1 (0) | firmware trace | [HR000_001-model-code](HR000_001-model-code.md) |
| HR 2-6 | SN[0..9] | Serial number (10 ASCII chars, SN[2n-2] low byte / SN[2n-1] high byte of HR n) | ASCII | — | — | no | medium | writable, no check | HMI trace | [HR002_006-SN](HR002_006-SN.md) |
| HR 7-8 | FWCode[0..3] | Firmware family code (4 ASCII chars, two per register, low byte first) | ASCII | — | — | no | medium | read-only (`IAAB`) | HMI trace | [HR007_008-FW-code](HR007_008-FW-code.md) |
| HR 9 low | Slave Ver | Redundant-CPU FW version | — | 1 | 0 | no | n/a (unused) | read-only (0) | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 9 high | Com Ver | Communication-CPU (ARM) FW version | hex | 1 | 0 | no | medium | read-only (0x16) | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 10 low | Cntl Ver | Control-CPU (DSP) FW version | — | 1 | 0 | no | n/a (unused) | read-only (0) | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 10 high | FWVer | FW version code | — | 1 | 0 | no | low | read-only (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | Clear energy + running-time records | — (command) | — | — | no | medium | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 1 | ResetSetting.AlltoDefault | Restore settings to defaults | — (command) | — | — | no | medium | write-only command | firmware trace | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | Correction coefficients to default | — (command) | — | — | no | low | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | Clear fault record | — (command) | — | — | no | low | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 4 | ResetSetting.MonitorData | Clear offline monitoring records | — (command) | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | Turn on BMS charge switch | — (command) | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | Turn on BMS discharge switch | — (command) | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 7 | ResetSetting.InvReboot | Restart inverter | — (command) | — | — | no | medium | write-only command | HMI trace | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bits 8-15 | ResetSetting.rsvd | reserved | — | — | — | no | — | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 12 low | Time_Year | Year (offset from 2000) | year | 1 | 0 | no | medium | 19-255 (17) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 12 high | Time_Month | Month | month | 1 | 0 | no | medium | 1-12 (1) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 13 low | Time_Date | Day of month | day | 1 | 0 | no | medium | 1-31 (1) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 13 high | Time_Hour | Hour | h | 1 | 0 | no | medium | 0-23 (0) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 14 low | Time_Minute | Minute | min | 1 | 0 | no | medium | 0-59 (0) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 14 high | Time_Second | Second | s | 1 | 0 | no | medium | 0-59 (0) | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 15 | Com Addr | Modbus slave address | — | 1 | 0 | no | medium | 0-150 (1) | HMI trace | [HR015-ComAddr](HR015-ComAddr.md) |
| HR 16 | Language | Language (0 English, 1 German) | enum | 1 | 0 | no | — | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR016-Language](HR016-Language.md) |
| HR 17 | (unnamed) | service flag | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 18 | FactoryTest | Factory test mode | enum | 1 | 0 | no | low | 0-10 (0) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 19 low | DeviceType | Device type | code | 1 | 0 | no | medium | read-only (50) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 19 high | BrandCode | Brand or region code | code | 0.5 | 0 | no | low | write 0-15 to HR 19 (0) | firmware trace | [GB-HR017_019-test-mode-device-type](GB-HR017_019-test-mode-device-type.md) |
| HR 20 bits 0-1 | SmartPort1Mode | Smart port 1 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 2-3 | SmartPort2Mode | Smart port 2 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 4-5 | SmartPort3Mode | Smart port 3 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 6-7 | SmartPort4Mode | Smart port 4 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 21 bit 0 | FuncEn.EPSEn | Off-grid (EPS) mode enable | bool | — | — | no | — | 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | Over-frequency load derate enable | bool | — | — | no | — | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 2 | FuncEn.DRMSEn | DRMS enable | bool | — | — | no | — | 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 3 | FuncEn.LVRTEn | Low-voltage ride-through enable | bool | — | — | no | — | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 4 | FuncEn.AntiIslandEn | Anti-islanding enable | bool | — | — | no | — | 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | Neutral (zero-ground) detect enable | bool | — | — | no | — | 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | Grid-connect power soft-start enable | bool | — | — | no | — | 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 7 | FuncEn.ACChargeEn | AC charge enable | bool | — | — | no | — | 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | Seamless off-grid switching enable | bool | — | — | no | — | 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 9 | FuncEn.SetToStandby | Normal/Standby (0 Standby, 1 Normal) | enum | — | — | no | — | 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | Forced discharge enable | bool | — | — | no | — | 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 11 | FuncEn.ForcedChgEn | Forced charge enable | bool | — | — | no | — | 0-1 (0) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 12 | FuncEn.ISOEn | ISO (PV insulation) detection enable | bool | — | — | no | — | 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 13 | FuncEn.GFCIEn | GFCI enable | bool | — | — | no | — | 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 14 | FuncEn.DCIEn | DCI enable | bool | — | — | no | — | 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 15 | FuncEn.FeedInGridEn | Export to grid enable | bool | — | — | no | — | 0-1 (1) | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 224 bit 0 | GenSOCVoltEnable | Generator start by SOC or voltage | bool | 1 | 0 | no | medium | 0-1 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 225 | GenRemoteStart | Generator remote start | bool | 1 | 0 | no | medium | 0-1 (0); write also takes any word, low byte kept | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 226 | GenWarmUpTime | Generator warm-up time | s | 1 | 0 | no | medium | 30-600 (120) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 227 | GenCoolDownTime | Generator cool-down time | s | 1 | 0 | no | medium | 30-600 (120) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 228 | GenRemoteOffTime | Generator remote auto turn-off time | min | 1 | 0 | no | medium | 5-30 (20) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 0-3 | SmartLoadEnable | Smart load enable (ports 1-4) | bits | 1 | 0 | no | medium | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 4-7 | SmartLoadGridAlwaysOn | Smart load on whenever grid is present (ports 1-4) | bits | 1 | 0 | no | medium | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 8-11 | ACCoupleEnable | AC couple enable (ports 1-4) | bits | 1 | 0 | no | medium | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 229 bits 12-15 | SheddingEnable | Smart load shedding mode (ports 1-4) | bits | 1 | 0 | no | medium | 0-15 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 230-233 lo | SmartLoadStartSOC | Smart load start SOC (ports 1-4) | % | 1 | 0 | no | medium | end + 5 to 100 (90) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 230-233 hi | SmartLoadEndSOC | Smart load end SOC (ports 1-4) | % | 1 | 0 | no | medium | 0 to start − 5 (60) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 234, 236, 238, 240 | SmartLoadStartVolt | Smart load start voltage (ports 1-4) | V | 0.1 | 1 | no | medium | end + 20 to 590 (540) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 235, 237, 239, 241 | SmartLoadEndVolt | Smart load end voltage (ports 1-4) | V | 0.1 | 1 | no | medium | 400 to start − 20 (480) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 242-245 lo | ACCoupleStartSOC | AC couple start SOC (ports 1-4) | % | 1 | 0 | no | medium | 0 to end − 5 (50) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 242-245 hi | ACCoupleEndSOC | AC couple end SOC (ports 1-4) | % | 1 | 0 | no | medium | start + 5 to 255 (90) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 246, 248, 250, 252 | ACCoupleStartVolt | AC couple start voltage (ports 1-4) | V | 0.1 | 1 | no | medium | 400 to end − 20 (500) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 247, 249, 251, 253 | ACCoupleEndVolt | AC couple end voltage (ports 1-4) | V | 0.1 | 1 | no | medium | start + 20 to 590 (540) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 254-257 | SheddingStartPVPower | Shedding start PV power (ports 1-4) | kW | 0.1 | 1 | no | medium | 0-255 (0); write also takes any word, low byte kept | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 258-261 lo | SheddingStartSOC | Shedding start SOC (ports 1-4) | % | 1 | 0 | no | medium | end + 5 to 100 (90) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 258-261 hi | SheddingEndSOC | Shedding end SOC (ports 1-4) | % | 1 | 0 | no | medium | 0 to start − 5 (60) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 262, 264, 266, 268 | SheddingStartVolt | Shedding start voltage (ports 1-4) | V | 0.1 | 1 | no | medium | end + 20 to 590 (540) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 263, 265, 267, 269 | SheddingEndVolt | Shedding end voltage (ports 1-4) | V | 0.1 | 1 | no | medium | 400 to start − 20 (480) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 270-275 | SmartLoad1Windows | Smart load port 1 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 276-281 | SmartLoad2Windows | Smart load port 2 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 282-287 | SmartLoad3Windows | Smart load port 3 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 288-293 | SmartLoad4Windows | Smart load port 4 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 294-299 | ACCouple1Windows | AC couple port 1 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 300-305 | ACCouple2Windows | AC couple port 2 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 306-311 | ACCouple3Windows | AC couple port 3 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 312-317 | ACCouple4Windows | AC couple port 4 time windows (lo hour, hi minute) | hh:mm | — | — | no | medium | hour 0-23, minute 0-59 (00:00) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 318 | GridFrequency | Nominal grid frequency (0 50 Hz, 1 60 Hz) | enum | 1 | 0 | no | low | 0-1 (1) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 319 | (unknown) | settings word `+0xF6` | — | 1 | 0 | no | — | any word (0) | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 320 | ClearEnergyRecords | Clear energy records (command) | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 321 | BusbarRating | Busbar current rating | A | 1 | 0 | no | medium | 50-5000 (240) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 322 | PendingSaveMask | Settings waiting to be saved | bits | 1 | 0 | no | low | writes ignored (0) | firmware trace | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2000 | (unnamed) | unused word | — | — | — | no | — | writes refused (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2001 | (unnamed) | unused word | — | — | — | no | — | writes refused (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | bits | 1 | 0 | no | medium | as HR 20 | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 2003-2098 | SmartPort_alias | Second address of HR 224-319 | — | — | — | no | medium | as HR 224-319 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2099 | BusbarRating_alias | Second address of HR 321 | A | 1 | 0 | no | medium | as HR 321 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2100 | ClearEnergyRecords_alias | Second address of HR 320 | bool | 1 | 0 | no | low | as HR 320 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2101 bit 0 | BusbarProtectionEn | Busbar (NEC) protection enable | bool | 1 | 0 | no | medium | 0-1 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2101 bits 1-4 | SmartLoadBySOCVolt | Smart load based on SOC or voltage | bits | 1 | 0 | no | medium | 0-15 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2101 bits 5-8 | SmartLoadByTime | Smart load based on time | bits | 1 | 0 | no | medium | 0-15 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2102 bit 0 | InverterCommBypass | Run without inverter data | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2102 bit 1 | GridWarningOff | Hide grid warnings | bool | 1 | 0 | no | low | 0-1 (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2103 | ShedPriority | Smart-load shedding order | bits | 1 | 0 | no | low | ranks must all differ (0x3210) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2104 | ShedPowerLimit | Smart-load total power limit | kW | 0.1 | 1 | no | low | 10-65535 (800) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2105 | LastSave_YearMonth | Last save: year, month | — | — | — | no | low | writes ignored (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2106 | LastSave_DayHour | Last save: day, hour | — | — | — | no | low | writes ignored (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
| HR 2107 | LastSave_MinuteSecond | Last save: minute, second | — | — | — | no | low | writes ignored (0) | firmware trace | [GB-HR2000_2107-smart-load-options](GB-HR2000_2107-smart-load-options.md) |
