# GridBOSS register fields

**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py) from the
`## GridBOSS` section of every register file that has one. Do not edit by hand; edit the
owning file (last column) and regenerate.

⚠️ **Separate from [`fields.md`](fields.md) on purpose.** Many numbers mean something else on a
GridBOSS, so never apply an inverter's field to it, or the reverse. Firmware:
`IAAB-16xx_20250925_APP_preENC` ([`docs/61`](../../61-gridboss-iaab.md)). Ratings follow
[`provenance.md`](provenance.md); `n/a (inherited)` means the register is served but does
nothing on this device.

**Coverage:** 292 of the 591 served registers are documented here.
Not covered yet:

- **IR:** 500-519, 555-593, 595, 597-599
- **HR:** 0-8, 10, 12-19, 21-136, 144, 158-160, 169-170, 176-177, 179-198, 201-223, 2000-2001, 2101-2107, 4097-4137, 4500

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
| HR 20 bits 0-1 | SmartPort1Mode | Smart port 1 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 2-3 | SmartPort2Mode | Smart port 2 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 4-5 | SmartPort3Mode | Smart port 3 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 6-7 | SmartPort4Mode | Smart port 4 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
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
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | bits | 1 | 0 | no | medium | as HR 20 | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 2003-2098 | SmartPort_alias | Second address of HR 224-319 | — | — | — | no | medium | as HR 224-319 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2099 | BusbarRating_alias | Second address of HR 321 | A | 1 | 0 | no | medium | as HR 321 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
| HR 2100 | ClearEnergyRecords_alias | Second address of HR 320 | bool | 1 | 0 | no | low | as HR 320 | black-box test | [GB-HR224_322-smart-ports](GB-HR224_322-smart-ports.md) |
