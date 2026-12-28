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
| IR 0 | — | unnamed | — | — | — | no | n/a (unused) | — | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 1 | Vgrid | Grid voltage, L1-L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 2 | Vups | Backup (UPS) output voltage, L1-L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 3 | GenVolt | Generator voltage | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 4 | Vgrid_L1 | Grid voltage, L1 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 5 | Vgrid_L2 | Grid voltage, L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 6 | Vups_L1 | Backup (UPS) output voltage, L1 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 7 | Vups_L2 | Backup (UPS) output voltage, L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 8 | Vgen_L1 | Generator voltage, L1 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 9 | Vgen_L2 | Generator voltage, L2 | V | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 10 | Igrid_L1 | Grid current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 11 | Igrid_L2 | Grid current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 12 | Iload_L1 | Non-backup load current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 13 | Iload_L2 | Non-backup load current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 14 | Igen_L1 | Generator current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 15 | Igen_L2 | Generator current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 16 | Iups_L1 | Backup load current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 17 | Iups_L2 | Backup load current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 18 | Iport1_L1 | Smart port 1 current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 19 | Iport1_L2 | Smart port 1 current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 20 | Iport2_L1 | Smart port 2 current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 21 | Iport2_L2 | Smart port 2 current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 22 | Iport3_L1 | Smart port 3 current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 23 | Iport3_L2 | Smart port 3 current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 24 | Iport4_L1 | Smart port 4 current, L1 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 25 | Iport4_L2 | Smart port 4 current, L2 | A | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 26 | Pgrid_L1 | Grid power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 27 | Pgrid_L2 | Grid power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 28 | Pload_L1 | Non-backup load power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 29 | Pload_L2 | Non-backup load power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 30 | Pgen_L1 | Generator power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 31 | Pgen_L2 | Generator power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 32 | Pups_L1 | Backup load power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 33 | Pups_L2 | Backup load power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 34 | Pport1_L1 | Smart port 1 power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 35 | Pport1_L2 | Smart port 1 power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 36 | Pport2_L1 | Smart port 2 power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 37 | Pport2_L2 | Smart port 2 power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 38 | Pport3_L1 | Smart port 3 power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 39 | Pport3_L2 | Smart port 3 power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 40 | Pport4_L1 | Smart port 4 power, L1 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 41 | Pport4_L2 | Smart port 4 power, L2 | W | 1 (signed) | 0 | no | high | read-only | firmware trace | [gridboss-voltages-powers](topics/gridboss-voltages-powers.md) |
| IR 42 | EloadNB_day | Non-backup load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 44 | Eups_day | Backup load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 46 | Eexport_day | Grid export energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 48 | Eimport_day | Grid import energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 50 | Egen_day | Generator energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 52 | Eport1_load_day | Smart port 1 smart-load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 54 | Eport2_load_day | Smart port 2 smart-load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 56 | Eport3_load_day | Smart port 3 smart-load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 58 | Eport4_load_day | Smart port 4 smart-load energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 60 | Eport1_ac_day | Smart port 1 AC-couple energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 62 | Eport2_ac_day | Smart port 2 AC-couple energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 64 | Eport3_ac_day | Smart port 3 AC-couple energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 66 | Eport4_ac_day | Smart port 4 AC-couple energy today | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 68/69 | EloadNB_all | Non-backup load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 72/73 | Eups_all | Backup load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 76/77 | Eexport_all | Grid export energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 80/81 | Eimport_all | Grid import energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 84/85 | Egen_all | Generator energy lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 88/89 | Eport1_load_all | Smart port 1 smart-load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 92/93 | Eport2_load_all | Smart port 2 smart-load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 96/97 | Eport3_load_all | Smart port 3 smart-load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 100/101 | Eport4_load_all | Smart port 4 smart-load energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 104/105 | Eport1_ac_all | Smart port 1 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 108/109 | Eport2_ac_all | Smart port 2 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 112/113 | Eport3_ac_all | Smart port 3 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 116/117 | Eport4_ac_all | Smart port 4 AC-couple energy, lifetime | kWh | 0.1 | 1 | no | high | read-only | firmware trace | [gridboss-energy](topics/gridboss-energy.md) |
| IR 120-121 | — | unnamed | — | — | — | no | n/a (unused) | — | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 122/123 | FaultCode | Active faults | bits | 1 | 0 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 124/125 | WarningCode | Active warnings | bits | 1 | 0 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 126 | ACSource | Selected AC source | code | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 127 | FactoryTestResult | Factory-test progress | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 128 | Fpll | Phase-lock frequency | Hz | 0.01 | 2 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 129 | Fgrid | Grid frequency | Hz | 0.01 | 2 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 130 | GenFreq | Generator frequency | Hz | 0.01 | 2 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 131 | SmartPortMode_input | Smart port modes (read-only copy) | bits | 1 | 0 | no | high | read-only | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| IR 500 | Port1RelayCloseCount | Smart port 1 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 501 | Port2RelayCloseCount | Smart port 2 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 502 | Port3RelayCloseCount | Smart port 3 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 503 | Port4RelayCloseCount | Smart port 4 relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 504 | GridRelayCloseCount | Grid relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 505 | GenRelayCloseCount | Generator relay closings | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 506 | Port1TripCount | Smart port 1 trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 507 | Port2TripCount | Smart port 2 trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 508 | Port3TripCount | Smart port 3 trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 509 | Port4TripCount | Smart port 4 trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 510 | GridOCPCount | Grid port over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 511 | GenOCPCount | Generator over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 512 | NBLoadOCPCount | Non-backup load over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 513 | BackupOCPCount | Backup load over-current trips | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 514 | Port1OpenReason | Smart port 1 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 515 | Port2OpenReason | Smart port 2 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 516 | Port3OpenReason | Smart port 3 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 517 | Port4OpenReason | Smart port 4 last opening | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 518 | GridOpenReason | Grid relay last opening | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 519 | GenOpenReason | Generator relay last opening | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 555-559 | — | unnamed | — | — | — | no | n/a (unused) | — | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 560 | VlegA_imbalance | Leg voltage at the largest imbalance, first leg | V | 0.1 | 1 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 561 | VlegB_imbalance | Leg voltage at the largest imbalance, second leg | V | 0.1 | 1 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 562 | VlegA_max | Highest leg voltage, first leg | V | 0.1 | 1 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 563 | VlegB_max | Highest leg voltage, second leg | V | 0.1 | 1 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 564-566 | — | unnamed | — | — | — | no | n/a (unused) | — | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 567 | PLLState | Phase-lock state | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 568 | GridLost | No grid | bool | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 569 | GenLost | No generator | bool | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 570 | GridFreqKnown | Grid frequency recognised | bool | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 571 | GenFreqKnown | Generator frequency recognised | bool | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 572 | ACSource_copy | Selected AC source (copy) | code | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 573 | VgridAvg | Average grid voltage | V | 0.1 | 1 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 574 | GridIs60Hz | Grid is 60 Hz | bool | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 575 | GenIs60Hz | Generator is 60 Hz | bool | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 576 | GridFrequency_copy | Nominal frequency setting | enum | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 577 | InverterStatusWord | Status word from the inverters | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 578 b0-1 | ACSource_bits | Selected AC source (bits) | code | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 578 b2-9, 12-15 | SystemBits | Other system state bits | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 578 b10 | GridRelayOn | Grid relay closed | bool | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 578 b11 | GenRelayOn | Generator relay closed | bool | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 579 b0-3 | PortRelayOn | Smart port relays closed | bits | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 579 b4-15 | SourceBits | Source state bits | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 580 | BatterySOC | Battery state of charge | % | 1 | 0 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 581 | BatteryVoltage | Battery voltage | V | 0.1 (signed) | 1 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 582 | PVPower | Total PV power | W | 1 | 0 | no | high | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 583 | ACCoupleRequest | AC-couple ports asked to be on | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 584 | PortRelayOn_copy | Copy of IR 579 | bits | 1 | 0 | no | medium | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 585 | CommWaitBits | Inverter data still missing | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 586 | InverterModel_L | Inverter's model code, low word | hex | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 587 | BatteryPermission | Battery charge and discharge permission | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 588 | GenWarmUpDone | Generator warm-up done | bool | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 589 | SettingsVersion | Settings layout version | — | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 590 | SamplesPerCycle | Samples per cycle in use | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 591 | SamplesPerCycle_grid | Samples per cycle, grid | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 592 | SamplesPerCycle_gen | Samples per cycle, generator | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 593 | SamplingTimer | Sampling timer | count | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 595 | ClockChipState | Clock chip state | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 596 | Constant596 | Constant 1 | — | — | — | no | n/a (unused) | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 597 | UpdateReady | Update handshake done | bool | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 598 | UpdateState | Update state | code | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| IR 599 | BusbarOverLimit | Busbar over its limit | bits | 1 | 0 | no | low | read-only | firmware trace | [gridboss-status](topics/gridboss-status.md) |
| HR 0 | Model (low word) | Model code, low word | hex | 1 | 0 | no | low | (0x0) | HMI trace | [identity](topics/identity.md) |
| HR 0 b0-4 | GridDefaultSel | Grid-protection default | enum | — | — | no | low | Modbus 0-20 (0) | firmware trace | [identity](topics/identity.md) |
| HR 0 b5-7 | PowerRatingCode | Power-rating code | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) | firmware trace | [identity](topics/identity.md) |
| HR 0 b8-9 | BatteryType | Battery type | enum | — | — | no | n/a (inherited) | Modbus 0-2 (0) | HMI trace | [identity](topics/identity.md) |
| HR 0 b10-14 | LithiumType | Lithium battery brand | — | — | — | no | n/a (inherited) | Modbus 0-31 (0) | HMI trace | [identity](topics/identity.md) |
| HR 0 b10-14 | LeadAcidCapacity | Lead-acid capacity | — | — | — | no | n/a (inherited) | Modbus 0-31 (0) | HMI trace | [identity](topics/identity.md) |
| HR 0 b15 | ModelLow_b15 | Model code, bit 15 | bool | — | — | no | low | Modbus 0-1 (0) | firmware trace | [identity](topics/identity.md) |
| HR 1 | Model (high word) | Model code, high word | hex | 1 | 0 | no | low | Modbus 0-65535 (0x0) | HMI trace | [identity](topics/identity.md) |
| HR 1 b0 | AFCIPollEn | Meter or CT | — | — | — | no | low | Modbus 0-1 (0) | firmware trace | [identity](topics/identity.md) |
| HR 1 b1-2 | MeterBrand | Meter brand | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) | firmware trace | [identity](topics/identity.md) |
| HR 1 b3 | ModelHigh_b3 | Model code, bit 19 | — | — | — | no | low | Modbus 0-1 (0) | firmware trace | [identity](topics/identity.md) |
| HR 1 b15 | ModelHigh_b15 | Model code, bit 31 | — | — | — | no | low | Modbus 0-1 (0) | firmware trace | [identity](topics/identity.md) |
| HR 2-6 | SN[0..9] | Serial number | ASCII | — | — | no | high | Modbus 0-65535 | HMI trace | [identity](topics/identity.md) |
| HR 7/8 | FWCode[0..3] | Firmware family | ASCII | — | — | no | high | read-only | HMI trace | [identity](topics/identity.md) |
| HR 9 b0-7 | Slave Ver | Safety CPU firmware version | — | 1 | 0 | no | n/a (unused) | read-only (0) | HMI trace | [identity](topics/identity.md) |
| HR 9 b8-15 | Com Ver | ARM firmware version | hex | 1 | 0 | no | medium | read-only (0x16) | HMI trace | [identity](topics/identity.md) |
| HR 10 b0-7 | Cntl Ver | DSP firmware version | — | 1 | 0 | no | n/a (unused) | read-only (0) | HMI trace | [identity](topics/identity.md) |
| HR 10 b8-15 | FWVer | Firmware version code | — | 1 | 0 | no | low | read-only (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [identity](topics/identity.md) |
| HR 11 b0 | ResetSetting.EnergyRecordClr | Clear the energy counters | command | — | — | no | medium | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 11 b1 | ResetSetting.AlltoDefault | Restore default settings | command | — | — | no | high | write-only command | firmware trace | [commands](topics/commands.md) |
| HR 11 b2 | ResetSetting.AdjRatioClr | Reset the correction coefficients | command | — | — | no | low | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 11 b3 | ResetSetting.FaultRecordClr | Clear the fault record | command | — | — | no | low | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 11 b4 | ResetSetting.MonitorData | Clear offline monitoring records | command | — | — | no | n/a (inherited) | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 11 b5 | ResetSetting.BMSChgSWOn | Turn on the BMS charge switch | command | — | — | no | n/a (inherited) | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | Turn on the BMS discharge switch | command | — | — | no | n/a (inherited) | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 11 b7 | ResetSetting.InvReboot | Restart | command | — | — | no | medium | write-only command | HMI trace | [commands](topics/commands.md) |
| HR 11 b8-15 | ResetSetting.rsvd | Reserved | — | — | — | no | n/a (inherited) | write-only command | EG4-18KPV-12LV-Modbus-Protocol.pdf | [commands](topics/commands.md) |
| HR 12 b0-7 | Time_Year | Clock: year | year | 1 | 0 | no | high | Modbus 19-255 (17) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 12 b8-15 | Time_Month | Clock: month | month | 1 | 0 | no | high | Modbus 1-12 (1) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 13 b0-7 | Time_Date | Clock: day | day | 1 | 0 | no | high | Modbus 1-31 (1) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 13 b8-15 | Time_Hour | Clock: hour | h | 1 | 0 | no | high | Modbus 0-23 (0) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 14 b0-7 | Time_Minute | Clock: minute | min | 1 | 0 | no | high | Modbus 0-59 (0) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 14 b8-15 | Time_Second | Clock: second | s | 1 | 0 | no | high | Modbus 0-59 (0) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 15 | Com Addr | Modbus address | — | 1 | 0 | no | medium | Modbus 0-150 (1) | HMI trace | [device-settings](topics/device-settings.md) |
| HR 16 | Language | Display language | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [device-settings](topics/device-settings.md) |
| HR 17 | ServiceFlag | Service flag | bool | 1 | 0 | no | low | Modbus 0-1 (0) | firmware trace | [gridboss-service](topics/gridboss-service.md) |
| HR 18 | FactoryTest | Factory test mode | enum | 1 | 0 | no | low | Modbus 0-10 (0) | firmware trace | [gridboss-service](topics/gridboss-service.md) |
| HR 19 b0-7 | DeviceType | Device type | code | 1 | 0 | no | medium | read-only (50) | firmware trace | [gridboss-service](topics/gridboss-service.md) |
| HR 19 b8-15 | BrandCode | Brand or region code | code | 0.5 | 0 | no | low | Modbus 0-15 (0) | firmware trace | [gridboss-service](topics/gridboss-service.md) |
| HR 20 b0-1 | SmartPort1Mode | Smart port 1 mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 20 b2-3 | SmartPort2Mode | Smart port 2 mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 20 b4-5 | SmartPort3Mode | Smart port 3 mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 20 b6-7 | SmartPort4Mode | Smart port 4 mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 21 b0 | FuncEn.EPSEn | Off-grid (EPS) output | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | Over-frequency derating | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b2 | FuncEn.DRMSEn | Demand response (DRMS) | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b3 | FuncEn.LVRTEn | Low-voltage ride-through | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b4 | FuncEn.AntiIslandEn | Anti-islanding | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b5 | FuncEn.NeutralDetectEn | Neutral detection | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | Soft start on the grid | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b7 | FuncEn.ACChargeEn | AC charging | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | Seamless off-grid switching | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b9 | FuncEn.SetToStandby | Normal or standby | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b10 | FuncEn.ForcedDischgEn | Forced discharge | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b11 | FuncEn.ForcedChgEn | PV charge priority | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b12 | FuncEn.ISOEn | PV insulation check | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 21 b13 | FuncEn.GFCIEn | Ground-fault detection | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b14 | FuncEn.DCIEn | DC-injection check | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 21 b15 | FuncEn.FeedInGridEn | Export to grid | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 22 | StartPVVolt | PV start voltage | — | — | — | no | n/a (inherited) | Modbus 1400-4500 (1400) | HMI trace | [pv](topics/pv.md) |
| HR 23 | ConnectTime | Grid connect delay | — | — | — | no | n/a (inherited) | Modbus 0-600 (300) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 24 | ReconnectTime | Grid reconnect delay | s | 1 | 0 | no | medium | Modbus 0-3600 (300) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 25 | GridVoltConnLow | Grid connect voltage, low | — | — | — | no | n/a (inherited) | Modbus 0-2399 (2200) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 26 | GridVoltConnHigh | Grid connect voltage, high | — | — | — | no | n/a (inherited) | Modbus 2401-3200 (2520) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 27 | GridFreqConnLow | Grid connect frequency, low | — | — | — | no | n/a (inherited) | Modbus 4500-5999 (5950) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 28 | GridFreqConnHigh | Grid connect frequency, high | — | — | — | no | n/a (inherited) | Modbus 5001-6700 (6010) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 29 | GridVoltLimit1Low | Grid under-voltage trip point, level 1 | V | 0.1 | 1 | no | medium | Modbus 1200-2399 (2112) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 30 | GridVoltLimit1High | Grid over-voltage trip point, level 1 | V | 0.1 | 1 | no | medium | Modbus 2401-2880 (2640) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 31 | GridVoltLimit1LowTime | Grid under-voltage trip time, level 1 | s | 0.01 | 2 | no | high | Modbus 1-65535 (2100) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 32 | GridVoltLimit1HighTime | Grid over-voltage trip time, level 1 | s | 0.01 | 2 | no | high | Modbus 1-65535 (1300) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 33 | GridVoltLimit2Low | Grid under-voltage trip point, level 2 | V | 0.1 | 1 | no | medium | Modbus 1200-2112 (1200) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 34 | GridVoltLimit2High | Grid over-voltage trip point, level 2 | V | 0.1 | 1 | no | medium | Modbus 2640-2880 (2880) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 35 | GridVoltLimit2LowTime | Grid under-voltage trip time, level 2 | s | 0.01 | 2 | no | high | Modbus 1-65535 (200) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 36 | GridVoltLimit2HighTime | Grid over-voltage trip time, level 2 | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 37 | GridVoltLimit3Low | Grid under-voltage trip point, level 3 | V | 0.1 | 1 | no | medium | Modbus 0-1200 (1200) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 38 | GridVoltLimit3High | Grid over-voltage trip point, level 3 | V | 0.1 | 1 | no | medium | Modbus 2880-3200 (2880) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 39 | GridVoltLimit3LowTime | Grid under-voltage trip time, level 3 | s | 0.01 | 2 | no | high | Modbus 1-65535 (200) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 40 | GridVoltLimit3HighTime | Grid over-voltage trip time, level 3 | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 41 | GridVoltMovAvgHigh | Grid over-voltage, moving average | V | 0.1 | 1 | no | medium | Modbus 2401-3200 (2640) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 42 | GridFreqLimit1Low | Grid under-frequency trip point, level 1 | Hz | 0.01 | 2 | no | medium | Modbus 5650-5999 (5850) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 43 | GridFreqLimit1High | Grid over-frequency trip point, level 1 | Hz | 0.01 | 2 | no | medium | Modbus 5001-6200 (6120) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 44 | GridFreqLimit1LowTime | Grid under-frequency trip time, level 1 | s | 0.01 | 2 | no | high | Modbus 1-65535 (30000) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 45 | GridFreqLimit1HighTime | Grid over-frequency trip time, level 1 | s | 0.01 | 2 | no | high | Modbus 1-65535 (30000) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 46 | GridFreqLimit2Low | Grid under-frequency trip point, level 2 | Hz | 0.01 | 2 | no | medium | Modbus 5650-5850 (5650) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 47 | GridFreqLimit2High | Grid over-frequency trip point, level 2 | Hz | 0.01 | 2 | no | medium | Modbus 6120-6200 (6200) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 48 | GridFreqLimit2LowTime | Grid under-frequency trip time, level 2 | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 49 | GridFreqLimit2HighTime | Grid over-frequency trip time, level 2 | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 50 | GridFreqLimit3Low | Grid under-frequency trip point, level 3 | Hz | 0.01 | 2 | no | medium | Modbus 4500-5650 (5650) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 51 | GridFreqLimit3High | Grid over-frequency trip point, level 3 | Hz | 0.01 | 2 | no | medium | Modbus 6200-6700 (6200) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 52 | GridFreqLimit3LowTime | Grid under-frequency trip time, level 3 | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 53 | GridFreqLimit3HighTime | Grid over-frequency trip time, level 3 | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) | HMI trace | [grid-protection](topics/grid-protection.md) |
| HR 54 | MaxQPercentForQV | Q(V) curve, most reactive power | — | — | — | no | n/a (inherited) | Modbus 0-80 (44) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 55 | V1L | Q(V) curve, low voltage 1 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (2352) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 56 | V2L | Q(V) curve, low voltage 2 | — | — | — | no | n/a (inherited) | Modbus 0-2399 (2208) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 57 | V1H | Q(V) curve, high voltage 1 | — | — | — | no | n/a (inherited) | Modbus 0-3200 (2448) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 58 | V2H | Q(V) curve, high voltage 2 | — | — | — | no | n/a (inherited) | Modbus 2401-3200 (2592) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 59 | ReactivePowerCMDType | Reactive power mode | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 60 | ActivePowerPercentCMD | Active power limit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 61 | ReactivePowerPercentCMD | Reactive power setpoint | — | — | — | no | n/a (inherited) | Modbus 0-80 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 62 | PFCMD | Power factor setpoint | — | — | — | no | n/a (inherited) | Modbus 750-1000, 1750-2000 (1000) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [grid-protection](topics/grid-protection.md) |
| HR 63 | PowerSoftStartSlope | Power soft-start rate | — | — | — | no | n/a (inherited) | Modbus 0-60000 (1000) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [inverter-power](topics/inverter-power.md) |
| HR 64 | ChargePowerPercentCMD | Charge power limit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [schedules](topics/schedules.md) |
| HR 65 | DischgPowerPercentCMD | Discharge power limit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [schedules](topics/schedules.md) |
| HR 66 | ACChgPowerCMD | AC charge power | — | — | — | no | n/a (inherited) | Modbus 0-50 (50) | HMI trace | [schedules](topics/schedules.md) |
| HR 67 | ACChgSOCLimit | AC charge stop SOC | — | — | — | no | n/a (inherited) | Modbus 1-100 (100) | HMI trace | [schedules](topics/schedules.md) |
| HR 68 b0-7 | ACChgStartHour | AC charge window 1, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 68 b8-15 | ACChgStartMinute | AC charge window 1, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 69 b0-7 | ACChgEndHour | AC charge window 1, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 69 b8-15 | ACChgEndMinute | AC charge window 1, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 70 b0-7 | ACChgStartHour1 | AC charge window 2, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 70 b8-15 | ACChgStartMinute1 | AC charge window 2, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 71 b0-7 | ACChgEndHour1 | AC charge window 2, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 71 b8-15 | ACChgEndMinute1 | AC charge window 2, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 72 b0-7 | ACChgStartHour2 | AC charge window 3, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 72 b8-15 | ACChgStartMinute2 | AC charge window 3, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 73 b0-7 | ACChgEndHour2 | AC charge window 3, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 73 b8-15 | ACChgEndMinute2 | AC charge window 3, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 74 | ChgFirstPowerCMD | PV charge priority power | — | — | — | no | n/a (inherited) | Modbus 50-50 (50) | HMI trace | [schedules](topics/schedules.md) |
| HR 75 | ChgFirstSOCLimit | PV charge priority stop SOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | HMI trace | [schedules](topics/schedules.md) |
| HR 76 b0-7 | ChgFirstStartHour | PV charge priority window 1, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 76 b8-15 | ChgFirstStartMinute | PV charge priority window 1, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 77 b0-7 | ChgFirstEndHour | PV charge priority window 1, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 77 b8-15 | ChgFirstEndMinute | PV charge priority window 1, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 78 b0-7 | ChgFirstStartHour1 | PV charge priority window 2, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 78 b8-15 | ChgFirstStartMinute1 | PV charge priority window 2, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 79 b0-7 | ChgFirstEndHour1 | PV charge priority window 2, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 79 b8-15 | ChgFirstEndMinute1 | PV charge priority window 2, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 80 b0-7 | ChgFirstStartHour2 | PV charge priority window 3, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 80 b8-15 | ChgFirstStartMinute2 | PV charge priority window 3, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 81 b0-7 | ChgFirstEndHour2 | PV charge priority window 3, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 81 b8-15 | ChgFirstEndMinute2 | PV charge priority window 3, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 82 | ForcedDischgPowerCMD | Forced discharge power | — | — | — | no | n/a (inherited) | Modbus 50-50 (50) | HMI trace | [schedules](topics/schedules.md) |
| HR 83 | ForcedDischgSOCLimit | Forced discharge stop SOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) | HMI trace | [schedules](topics/schedules.md) |
| HR 84 b0-7 | ForcedDischgStartHour | Forced discharge window 1, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 84 b8-15 | ForcedDischgStartMinute | Forced discharge window 1, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 85 b0-7 | ForcedDischgEndHour | Forced discharge window 1, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 85 b8-15 | ForcedDischgEndMinute | Forced discharge window 1, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 86 b0-7 | ForcedDischgStartHour1 | Forced discharge window 2, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 86 b8-15 | ForcedDischgStartMinute1 | Forced discharge window 2, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 87 b0-7 | ForcedDischgEndHour1 | Forced discharge window 2, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 87 b8-15 | ForcedDischgEndMinute1 | Forced discharge window 2, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 88 b0-7 | ForcedDischgStartHour2 | Forced discharge window 3, start hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 88 b8-15 | ForcedDischgStartMinute2 | Forced discharge window 3, start minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 89 b0-7 | ForcedDischgEndHour2 | Forced discharge window 3, end hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 89 b8-15 | ForcedDischgEndMinute2 | Forced discharge window 3, end minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [schedules](topics/schedules.md) |
| HR 90 | EPSVoltageSet | Off-grid output voltage | — | — | — | no | n/a (inherited) | Modbus 202, 208, 220, 230, 240 (240) | HMI trace | [off-grid-output](topics/off-grid-output.md) |
| HR 91 | EPSFreqSet | Off-grid output frequency | — | — | — | no | n/a (inherited) | Modbus 50, 60 (60) | HMI trace | [off-grid-output](topics/off-grid-output.md) |
| HR 92 | LockInGridVForPFCurve | Power factor curve, lock-in voltage | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 93 | LockOutGridVForPFCurve | Power factor curve, lock-out voltage | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 94 | LockInPowerForQVCurve | Q(V) curve, lock-in power | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 95 | LockOutPowerForQVCurve | Q(V) curve, lock-out power | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 96 | DelayTimeForQVCurve | Q(V) curve, delay | — | — | — | no | n/a (inherited) | Modbus 0-65535 (5) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 97 | DelayTimeForOverFDerate | Over-frequency derating, delay | — | — | — | no | n/a (inherited) | Modbus 0-1000 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 98 | LeftoverWord98 | Leftover word 98 | — | — | — | no | n/a (inherited) | read-only (0) | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 99 | ChargeVoltRef | Charge voltage | — | — | — | no | n/a (inherited) | Modbus 540-590 (550) | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 100 | CutVoltForDischg | Off-grid discharge cut-off voltage | — | — | — | no | n/a (inherited) | Modbus 400-400 (400) | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 101 | ChargeCurr | Charge current limit | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 102 | DischgCurr | Discharge current limit | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 103 | MaxBackFlow | Export (feed-in) power limit | — | — | — | no | n/a (inherited) | Modbus 0-255 (120) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 104 | DischgChgSWCMD | Switch between charge and discharge (command) | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [discharge-limits](topics/discharge-limits.md) |
| HR 105 | EOD | On-grid discharge cut-off SOC | — | — | — | no | n/a (inherited) | Modbus 0-90 (10) | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 106 | TemprLowerLimitDischg | Discharge temperature, lowest | — | — | — | no | n/a (inherited) | Modbus -32768..100 (-200) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 107 | TemprUpperLimitDischg | Discharge temperature, highest | — | — | — | no | n/a (inherited) | Modbus 300-32767 (550) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 108 | TemprLowerLimitChg | Charge temperature, lowest | — | — | — | no | n/a (inherited) | Modbus -32768..100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 109 | TemprUpperLimitChg | Charge temperature, highest | — | — | — | no | n/a (inherited) | Modbus 300-32767 (400) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | Off-grid without a battery | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | Fast zero export | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | Micro-grid | bool | — | — | no | medium | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b3 | FunctionEn1.ubBatShared | Shared battery | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | Charge last | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | CT ratio | — | — | — | no | n/a (inherited) | Modbus 0-3 (1) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | Buzzer | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | Hybrid mode | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | PV CT ratio | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | Green function | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | Battery ECO | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 111 | HistoryDays | Send stored history (command) | days | 1 | 0 | no | low | Modbus 0-90 (0) | firmware trace | [gridboss-service](topics/gridboss-service.md) |
| HR 112 | SetSystemType | Parallel system type | — | — | — | no | n/a (inherited) | Modbus 1-4 (1) | HMI trace | [parallel](topics/parallel.md) |
| HR 113 | SetComposedPhase | Phase in a parallel system | — | — | — | no | n/a (inherited) | any value; not stored (17) | HMI trace | [parallel](topics/parallel.md) |
| HR 114 | ClearFunction | Clear parallel fault (command) | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [discharge-limits](topics/discharge-limits.md) |
| HR 115 | OVFDerateStartPoint | Over-frequency derating, start | — | — | — | no | n/a (inherited) | Modbus 5001-6303 (6004) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [discharge-limits](topics/discharge-limits.md) |
| HR 116 | PtoUserStartdischg | Grid import that starts discharge | — | — | — | no | n/a (inherited) | Modbus 0-65535 (100) | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 117 | LeftoverWord117 | Leftover word 117 | — | — | — | no | n/a (inherited) | Modbus 0-99 (-50) | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 118 | VbatStartDerating | Discharge derating, start voltage | — | — | — | no | n/a (inherited) | Modbus 400-529 (400) | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 119 | wCT_PowerOffset | CT power offset | — | — | — | no | n/a (inherited) | Modbus -9999..9999 (0) | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | Half-hour AC-charge start enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 120 b1-3 | stSysEnable.ACChargeType | AC charge based on | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | Discharge control | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 120 b6 | stSysEnable.OnGridEODType | On-grid end of discharge based on | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches](topics/function-switches.md) |
| HR 120 b7 | stSysEnable.GenChargeType | Generator charge based on | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches](topics/function-switches.md) |
| HR 121 | Q2_QV | Q(V) curve, Q2 | — | — | — | no | n/a (inherited) | Modbus 0-80 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 122 | LeftoverWord122 | Leftover word 122 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 123 | RegionFlags | Region and service flags | bits | 1 | 0 | no | low | Modbus 0-1 (0) | firmware trace | [gridboss-service](topics/gridboss-service.md) |
| HR 124 | OVFDerateEndPoint | Over-frequency derating, end | — | — | — | no | n/a (inherited) | Modbus 6005-6700 (6304) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 125 | SOCLowLimitForEPSDischg | Off-grid discharge cut-off SOC | — | — | — | no | n/a (inherited) | Modbus 0-10 (0) | HMI trace | [reactive-power](topics/reactive-power.md) |
| HR 126 | OptimalChg_DisChg.Time0-Time7 | Half-hour marks, 00:00-04:00 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [ac-charge](topics/ac-charge.md) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | Half-hour marks, 04:00-08:00 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [ac-charge](topics/ac-charge.md) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | Half-hour marks, 08:00-12:00 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [ac-charge](topics/ac-charge.md) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | Half-hour marks, 12:00-16:00 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [ac-charge](topics/ac-charge.md) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | Half-hour marks, 16:00-20:00 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [ac-charge](topics/ac-charge.md) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | Half-hour marks, 20:00-00:00 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [ac-charge](topics/ac-charge.md) |
| HR 132 b0-7 | BatCellVoltLow | Cell voltage, lower limit | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 132 b8-15 | BatCellVoltHigh | Cell voltage, upper limit | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 133 b0-7 | BatCellSerialNum | Cells in series | — | — | — | no | n/a (inherited) | Modbus 0-200 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 133 b8-15 | BatCellParaNum | Cells in parallel | — | — | — | no | n/a (inherited) | Modbus 0-200 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 134 | UVFDerateStartPoint | Under-frequency response, start | — | — | — | no | n/a (inherited) | Modbus 5696-6000 (5996) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 135 | UVFDerateEndPoint | Under-frequency response, end | — | — | — | no | n/a (inherited) | Modbus 0-5996 (5696) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 136 | OVFDerateRatio | Frequency derating, slope | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 137 | SpecLoadCompensate | Special-load compensation, limit | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 138-143 | — | not served | — | — | — | no | n/a (not served) | — | firmware trace | [battery-setup](topics/battery-setup.md) |
| HR 144 | FloatChargeVolt | Float voltage | — | — | — | no | n/a (inherited) | Modbus 500-550 (540) | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 145 | — | not served | — | — | — | no | n/a (not served) | — | firmware trace | [off-grid-output](topics/off-grid-output.md) |
| HR 146 | LineMode | AC input range | — | — | — | no | n/a (not served) | — | HMI trace | [grid](topics/grid.md) |
| HR 147 | Battery capacity | Battery capacity (setting) | — | — | — | no | n/a (not served) | — | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 148 | Battery nominal Voltage | Battery nominal voltage | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 149 | EqualizationVolt | Equalization voltage | — | — | — | no | n/a (not served) | — | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 150 | EqualizationInterval | Equalization interval | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 151 | EqualizationTime | Equalization duration | — | — | — | no | n/a (not served) | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [battery-setup](topics/battery-setup.md) |
| HR 158 | ACChgStartVolt | AC charge start voltage | — | — | — | no | n/a (inherited) | Modbus 385-520 (385) | HMI trace | [ac-charge](topics/ac-charge.md) |
| HR 159 | ACChgEndVolt | AC charge end voltage | — | — | — | no | n/a (inherited) | Modbus 480-590 (560) | HMI trace | [ac-charge](topics/ac-charge.md) |
| HR 160 | ACChgStartSOC | AC charge start SOC | — | — | — | no | n/a (inherited) | Modbus 0-90 (5) | HMI trace | [ac-charge](topics/ac-charge.md) |
| HR 161 | ACChgEndSOC | AC charge end SOC | — | — | — | no | n/a (not served) | — | HMI trace | [ac-charge](topics/ac-charge.md) |
| HR 162 | BatLowVoltage | Low-battery warning voltage | — | — | — | no | n/a (not served) | — | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 163 | — | not served | — | — | — | no | n/a (not served) | — | firmware trace | [discharge-limits](topics/discharge-limits.md) |
| HR 164 | BatLowSOC | Low-battery warning SOC | — | — | — | no | n/a (not served) | — | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 165-167 | — | not served | — | — | — | no | n/a (not served) | — | firmware trace | [discharge-limits](topics/discharge-limits.md) |
| HR 168 | ACChgBatCurrent | AC charge current | — | — | — | no | n/a (not served) | — | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 169 | OngridEOD_Voltage | On-grid discharge cut-off voltage | — | — | — | no | n/a (inherited) | Modbus 400-560 (400) | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 170 | RelayOverrideCmd | Relay override (service command) | bits | — | — | no | low | Modbus 0-65535 (0) | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 171-175 | — | not served | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 176 | MaxGridInputPower | Max grid input power | — | — | — | no | n/a (inherited) | Modbus 0-65535 (65535) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 177 | GenRatePower | Generator input power, limit | kW | 0.1 | 1 | no | high | manual 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-65535 (120) | HMI trace | [generator](topics/generator.md) |
| HR 178 b0 | Fan1Slope | Fan 1 custom limit, enable | — | — | — | no | n/a (not served) | — | HMI trace | [temperatures-fans](topics/temperatures-fans.md) |
| HR 178 b1-7 | Fan1MaxSpeed | Fan 1 speed limit | — | — | — | no | n/a (not served) | — | HMI trace | [temperatures-fans](topics/temperatures-fans.md) |
| HR 178 b8 | Fan2Slope | Fan 2 custom limit, enable | — | — | — | no | n/a (not served) | — | HMI trace | [temperatures-fans](topics/temperatures-fans.md) |
| HR 178 b9-15 | Fan2MaxSpeed | Fan 2 speed limit | — | — | — | no | n/a (not served) | — | HMI trace | [temperatures-fans](topics/temperatures-fans.md) |
| HR 179 b0 | ACCTDirection | Grid CT direction | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b1 | PVCTDirection | PV CT direction | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b2 | AFCIAlarmClr | Clear PV arc fault | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b3 | BatWakeupEn | Battery wake-up | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b4 | VoltWattEn | Volt-watt, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b5 | TriptimeUnit | Trip-time unit | enum | — | — | no | high | Modbus 0-1 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b6 | ActPowerCMDEn | Active-power command, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b7 | GridPeakShavingEn | Grid peak shaving, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b8 | GenBoostEn | Generator boost, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b9 | ACChgOperatingMode | AC charge control by | enum | — | — | no | high | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b10 | DischgOperatingMode | Discharge control by | enum | — | — | no | high | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b11 | ACCoupleEn | AC couple, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b12 | PVArcEn | PV arc detection, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b13 | SmartLoadEn | Smart load, enable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b14 | RSDDisable | Rapid shutdown, disable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 179 b15 | GridAlwaysOn | Smart load always on with the grid | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) | HMI trace | [function-switches-2](topics/function-switches-2.md) |
| HR 180 | AFCIArcThreshold | Arc threshold | — | — | — | no | n/a (inherited) | Modbus 0-65535 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [arc-fault](topics/arc-fault.md) |
| HR 181 | VoltWatt_V1 | Volt-watt curve, V1 | — | — | — | no | n/a (inherited) | Modbus 2520-2616 (2544) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 182 | VoltWatt_V2 | Volt-watt curve, V2 | — | — | — | no | n/a (inherited) | Modbus 2568-2640 (2640) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 183 | VoltWatt_DelayTime | Volt-watt response time | — | — | — | no | n/a (inherited) | Modbus 0-65535 (10) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 184 | VoltWatt_P2 | Volt-watt curve, P2 | — | — | — | no | n/a (inherited) | Modbus 0-200 (20) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 185 | Vref_QV | Q(V) reference voltage | — | — | — | no | n/a (inherited) | Modbus 0-65535 (2400) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 186 | Vref_filtertime | Q(V) reference filter time | — | — | — | no | n/a (inherited) | Modbus 0-8000 (300) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 187 | Q3_QV | Q(V) curve, Q3 | — | — | — | no | n/a (inherited) | Modbus 0-80 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 188 | Q4_QV | Q(V) curve, Q4 | — | — | — | no | n/a (inherited) | Modbus 0-80 (44) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 189 | P1_QP | Q(P) curve, P1 | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 190 | P2_QP | Q(P) curve, P2 | — | — | — | no | n/a (inherited) | Modbus 0-100 (50) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 191 | P3_QP | Q(P) curve, P3 | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 192 | P4_QP | Q(P) curve, P4 | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 193 | UVFIncreaseRatio | Under-frequency response, slope | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [reactive-power](topics/reactive-power.md) |
| HR 194 | GenChgStartVolt | Generator charge start voltage | V | 0.1 | 1 | no | high | Modbus 400-570; Monitor Center 400-570; EG4 Connect 384-520 (400) | HMI trace | [generator](topics/generator.md) |
| HR 195 | GenChgEndVolt | Generator charge end voltage | V | 0.1 | 1 | no | high | Modbus 420-590; Monitor Center 420-590; EG4 Connect 480-590 (560) | HMI trace | [generator](topics/generator.md) |
| HR 196 | GenChgStartSOC | Generator charge start SOC | % | 1 | 0 | no | high | Modbus 0-95; EG4 Connect 0-90 (10) | HMI trace | [generator](topics/generator.md) |
| HR 197 | GenChgEndSOC | Generator charge end SOC | % | 1 | 0 | no | high | Modbus 5-100; Monitor Center 0-100; EG4 Connect 20-100 (100) | HMI trace | [generator](topics/generator.md) |
| HR 198 | MaxGenChgBatCurr | Generator charge current | A | 1 | 0 | no | high | manual 0-250; Modbus 0-4000; Monitor Center 0-250; EG4 Connect 0-250 (60) | HMI trace | [generator](topics/generator.md) |
| HR 199-200 | — | unnamed | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 201 | PVChgFirstStopVolt | PV charge priority, stop voltage | — | — | — | no | n/a (inherited) | Modbus 480-590 (560) | HMI trace | [schedules](topics/schedules.md) |
| HR 202 | ForcedDischgStopVolt | Forced discharge stop voltage | — | — | — | no | n/a (inherited) | Modbus 400-560 (400) | HMI trace | [discharge-limits](topics/discharge-limits.md) |
| HR 203 | GridRegulation | Grid regulation | enum | — | — | no | low | Modbus 0-2, 5-6 (0) | HMI trace | [grid](topics/grid.md) |
| HR 204 | BatCapacityMirror | Lead-acid battery capacity (HR 204) | — | — | — | no | n/a (inherited) | Modbus 50-850 (0) | HMI trace | [battery-setup](topics/battery-setup.md) |
| HR 205 | GridType | Grid type | enum | — | — | no | low | Modbus 0-1 (0) | HMI trace | [grid](topics/grid.md) |
| HR 206 | PeakShavingPower1 | Grid peak shaving, power 1 | — | — | — | no | n/a (inherited) | Modbus 0-255 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 207 | PeakShavingStartSOC1 | Grid peak shaving, start SOC 1 | — | — | — | no | n/a (inherited) | Modbus 11-100 (50) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 208 | PeakShavingStartVolt1 | Grid peak shaving, start voltage 1 | — | — | — | no | n/a (inherited) | Modbus 400-590 (520) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 209 b0-7 | PeakShavingT1StartHour | Peak shaving window 1 start, hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 209 b8-15 | PeakShavingT1StartMinute | Peak shaving window 1 start, minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 210 b0-7 | PeakShavingT1EndHour | Peak shaving window 1 end, hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 210 b8-15 | PeakShavingT1EndMinute | Peak shaving window 1 end, minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 211 b0-7 | PeakShavingT2StartHour | Peak shaving window 2 start, hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 211 b8-15 | PeakShavingT2StartMinute | Peak shaving window 2 start, minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 212 b0-7 | PeakShavingT2EndHour | Peak shaving window 2 end, hour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 212 b8-15 | PeakShavingT2EndMinute | Peak shaving window 2 end, minute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | — | — | — | no | n/a (inherited) | Modbus 400-590 (540) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | — | — | — | no | n/a (inherited) | Modbus 400-570 (480) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | — | — | — | no | n/a (inherited) | Modbus 5-100 (90) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | — | — | — | no | n/a (inherited) | Modbus 0-95 (60) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | — | — | — | no | n/a (inherited) | Modbus 0-255 (5) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 218 | PeakShavingStartSOC2 | Grid peak shaving, start SOC 2 | — | — | — | no | n/a (inherited) | Modbus 11-100 (50) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 219 | PeakShavingStartVolt2 | Grid peak shaving, start voltage 2 | — | — | — | no | n/a (inherited) | Modbus 400-590 (520) | HMI trace | [grid-power](topics/grid-power.md) |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | — | — | — | no | n/a (inherited) | Modbus 0-99 (50) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (90) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | — | — | — | no | n/a (inherited) | Modbus 400-589 (500) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | — | — | — | no | n/a (inherited) | Modbus 0-590 (540) | HMI trace | [ac-couple-smart-load](topics/ac-couple-smart-load.md) |
| HR 224 b0 | GenSOCVoltEnable | Generator start by SOC or voltage | bool | 1 | 0 | no | high | Modbus 0-1 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 225 | GenRemoteStart | Generator remote start | bool | 1 | 0 | no | high | Modbus 0-1 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 226 | GenWarmUpTime | Generator warm-up time | s | 1 | 0 | no | high | Modbus 30-600; Monitor Center 30-600; EG4 Connect 30-600 (120) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 227 | GenCoolDownTime | Generator cool-down time | s | 1 | 0 | no | high | Modbus 30-600; EG4 Connect 30-600 (120) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 228 | GenRemoteOffTime | Generator remote auto turn-off time | min | 1 | 0 | no | high | Modbus 5-30; Monitor Center 5-20; EG4 Connect 5-30 (20) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 229 b0-3 | SmartLoadEnable | Smart load enable (ports 1-4) | bits | 1 | 0 | no | high | Modbus 0-15 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 229 b4-7 | SmartLoadGridAlwaysOn | Smart load on whenever grid is present (ports 1-4) | bits | 1 | 0 | no | high | Modbus 0-15 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 229 b8-11 | ACCoupleEnable | AC couple enable (ports 1-4) | bits | 1 | 0 | no | high | Modbus 0-15 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 229 b12-15 | SheddingEnable | Smart load shedding mode (ports 1-4) | bits | 1 | 0 | no | high | Modbus 0-15 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 230-233 b0-7 | SmartLoadStartSOC | Smart load start SOC | % | 1 | 0 | no | high | Modbus 5-100; Monitor Center 0-100; EG4 Connect 0-100 (90) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 230-233 b8-15 | SmartLoadEndSOC | Smart load end SOC | % | 1 | 0 | no | high | Modbus 0-95; Monitor Center 0-100; EG4 Connect 0-100 (60) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 234, 236, 238, 240 | SmartLoadStartVolt | Smart load start voltage | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 235, HR 237, HR 239, HR 241; Monitor Center 400-590; EG4 Connect 400-590 (540) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 235, 237, 239, 241 | SmartLoadEndVolt | Smart load end voltage | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 234, HR 236, HR 238, HR 240; Monitor Center 400-590; EG4 Connect 400-590 (480) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 242-245 b0-7 | ACCoupleStartSOC | AC couple start SOC | % | 1 | 0 | no | high | Modbus 0-250; Monitor Center 0-100; EG4 Connect 0-100 (50) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 242-245 b8-15 | ACCoupleEndSOC | AC couple end SOC | % | 1 | 0 | no | high | Modbus 5-255; Monitor Center 0-100; EG4 Connect 0-100 (90) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 246, 248, 250, 252 | ACCoupleStartVolt | AC couple start voltage | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 247, HR 249, HR 251, HR 253; Monitor Center 400-520; EG4 Connect 400-520 (500) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 247, 249, 251, 253 | ACCoupleEndVolt | AC couple end voltage | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 246, HR 248, HR 250, HR 252; Monitor Center 480-590; EG4 Connect 480-590 (540) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 254-257 | SheddingStartPVPower | Shedding start PV power (ports 1-4) | kW | 0.1 | 1 | no | high | Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-255 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 258-261 b0-7 | SheddingStartSOC | Shedding start SOC (ports 1-4) | % | 1 | 0 | no | high | Modbus 5-100; Monitor Center 0-100; EG4 Connect 0-100 (90) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 258-261 b8-15 | SheddingEndSOC | Shedding end SOC (ports 1-4) | % | 1 | 0 | no | high | Modbus 0-95; Monitor Center 0-100; EG4 Connect 0-100 (60) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 262, 264, 266, 268 | SheddingStartVolt | Shedding start voltage (ports 1-4) | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 263, HR 265, HR 267, HR 269; Monitor Center 400-520; EG4 Connect 400-520 (540) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 263, 265, 267, 269 | SheddingEndVolt | Shedding end voltage (ports 1-4) | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 262, HR 264, HR 266, HR 268; Monitor Center 480-590; EG4 Connect 480-590 (480) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 270, 276, 282, 288 b0-7 | SmartLoadT1StartHour | Smart load window 1 start, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 270, 276, 282, 288 b8-15 | SmartLoadT1StartMinute | Smart load window 1 start, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 271, 277, 283, 289 b0-7 | SmartLoadT1EndHour | Smart load window 1 end, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 271, 277, 283, 289 b8-15 | SmartLoadT1EndMinute | Smart load window 1 end, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 272, 278, 284, 290 b0-7 | SmartLoadT2StartHour | Smart load window 2 start, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 272, 278, 284, 290 b8-15 | SmartLoadT2StartMinute | Smart load window 2 start, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 273, 279, 285, 291 b0-7 | SmartLoadT2EndHour | Smart load window 2 end, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 273, 279, 285, 291 b8-15 | SmartLoadT2EndMinute | Smart load window 2 end, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 274, 280, 286, 292 b0-7 | SmartLoadT3StartHour | Smart load window 3 start, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 274, 280, 286, 292 b8-15 | SmartLoadT3StartMinute | Smart load window 3 start, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 275, 281, 287, 293 b0-7 | SmartLoadT3EndHour | Smart load window 3 end, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 275, 281, 287, 293 b8-15 | SmartLoadT3EndMinute | Smart load window 3 end, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 294, 300, 306, 312 b0-7 | ACCoupleT1StartHour | AC couple window 1 start, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 294, 300, 306, 312 b8-15 | ACCoupleT1StartMinute | AC couple window 1 start, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 295, 301, 307, 313 b0-7 | ACCoupleT1EndHour | AC couple window 1 end, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 295, 301, 307, 313 b8-15 | ACCoupleT1EndMinute | AC couple window 1 end, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 296, 302, 308, 314 b0-7 | ACCoupleT2StartHour | AC couple window 2 start, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 296, 302, 308, 314 b8-15 | ACCoupleT2StartMinute | AC couple window 2 start, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 297, 303, 309, 315 b0-7 | ACCoupleT2EndHour | AC couple window 2 end, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 297, 303, 309, 315 b8-15 | ACCoupleT2EndMinute | AC couple window 2 end, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 298, 304, 310, 316 b0-7 | ACCoupleT3StartHour | AC couple window 3 start, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 298, 304, 310, 316 b8-15 | ACCoupleT3StartMinute | AC couple window 3 start, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 299, 305, 311, 317 b0-7 | ACCoupleT3EndHour | AC couple window 3 end, hour (ports 1-4) | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 299, 305, 311, 317 b8-15 | ACCoupleT3EndMinute | AC couple window 3 end, minute (ports 1-4) | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 318 | GridFrequency | Nominal grid frequency | enum | 1 | 0 | no | high | Modbus 0-1; EG4 Connect 0-1 (1) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 319 | LeftoverWord319 | Leftover word 319 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 320 | RestartRequest | Save and restart (command) | bool | 1 | 0 | no | low | Modbus 0-1 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 321 | BusbarRating | Busbar current rating | A | 1 | 0 | no | high | Modbus 50-5000 (240) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 322 | PendingSaveMask | Settings waiting to be saved | bits | 1 | 0 | no | low | any value; not stored (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 601 | BatVoltSampleDisable | Battery voltage sampling, disable | — | — | — | no | n/a (not served) | — | Monitor Center | [diagnostics](topics/diagnostics.md) |
| HR 602 | AFCIChannelMask | PV arc-fault channels | — | — | — | no | n/a (not served) | — | firmware trace | [arc-fault](topics/arc-fault.md) |
| HR 603 | FreqSelfAdaptEn | Frequency self-adaptation, enable | — | — | — | no | n/a (not served) | — | Monitor Center | [diagnostics](topics/diagnostics.md) |
| HR 604 | FanSpeedManual | Fan speed, manual | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 605 | OutputPhaseOrder | Phase order at 120/208 V | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 606 | BatWarningBuzzerEn | Battery warning buzzer, enable | — | — | — | no | n/a (not served) | — | Monitor Center | [diagnostics](topics/diagnostics.md) |
| HR 607 | HoldWord607 | Unknown switch 607 | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 608 | HoldWord608 | Unknown setting 608 | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 609 | HoldWord609 | Unknown switch 609 | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 610 | BMSChgTaperEn | Taper charging near the BMS limit | — | — | — | no | n/a (not served) | — | firmware trace | [diagnostics](topics/diagnostics.md) |
| HR 2000-2001 | — | unnamed | — | — | — | no | — | — | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | bits | 1 | 0 | no | high | Modbus 0-255 (0) | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2003-2097 | SmartPort_alias | Smart port settings (second address) | — | — | — | no | medium | — | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2098 | SmartPort_alias | Smart port settings (second address) | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2099 | BusbarRating_alias | Second address of HR 321 | A | 1 | 0 | no | high | Modbus 50-5000 (240) | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2100 | RestartRequest_alias | Second address of HR 320 | bool | 1 | 0 | no | low | Modbus 0-1 | black-box test | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2101 b0 | BusbarProtectionEn | Busbar (NEC) protection enable | bool | 1 | 0 | no | medium | Modbus 0-1 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2101 b1-4 | SmartLoadBySOCVolt | Smart load based on SOC/Volt (ports 1-4) | bits | 1 | 0 | no | high | Modbus 0-15 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2101 b5-8 | SmartLoadByTimeAndSOCVolt | Smart load based on Time + SOC/Volt (ports 1-4) | bits | 1 | 0 | no | high | Modbus 0-15 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2102 b0 | InverterCommBypass | Run without inverter data | bool | 1 | 0 | no | low | Modbus 0-1; EG4 Connect 0-1 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2102 b1 | GridWarningOff | Hide grid warnings | bool | 1 | 0 | no | low | Modbus 0-1 (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2103 | ShedPriority | Smart-load shedding order | bits | 1 | 0 | no | high | (12816) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2104 | ShedPowerLimit | Smart-load total power limit | kW | 0.1 | 1 | no | medium | Modbus 10-65535 (800) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2105 | LastSave_YearMonth | Last save: year, month | — | — | — | no | low | any value; not stored (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2106 | LastSave_DayHour | Last save: day, hour | — | — | — | no | low | any value; not stored (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 2107 | LastSave_MinuteSecond | Last save: minute, second | — | — | — | no | low | any value; not stored (0) | firmware trace | [gridboss-smart-ports](topics/gridboss-smart-ports.md) |
| HR 4097-4121 | CalibVI | Voltage and current calibration | — | — | — | no | low | (1024) | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4122-4137 | CalibPower | Power calibration | — | — | — | no | low | (1024) | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4500 | ManualOutputs | Manual output control | bool | 1 | 0 | no | low | Modbus 0-1 (0) | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4501 | GridRelay | Grid relay | bool | 1 | 0 | no | low | Modbus 0-1 | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4502 | GenRelay | Generator relay | bool | 1 | 0 | no | low | Modbus 0-1 | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4503-4506 | PortRelay | Smart port relays (ports 1-4) | bool | 1 | 0 | no | low | Modbus 0-1 | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4507 | RestartManual | Save and restart (command) | — | — | — | no | low | write-only command | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4508 | GenStartOutput | Generator start output | bool | 1 | 0 | no | low | Modbus 0-1 | black-box test | [gridboss-service](topics/gridboss-service.md) |
| HR 4509 | OutputD6 | Unknown output | bool | 1 | 0 | no | low | Modbus 0-1 | black-box test | [gridboss-service](topics/gridboss-service.md) |
