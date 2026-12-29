# 18kPV firmware: what changed

<!-- Written by tools/changelog_docs.py from docs/wiring/ARM-UART5-dongle/data/changelog/18kpv/. Don't edit this page. -->

Each version listed here was compared function by function with the one before it (how: [docs/82](../82-firmware-lineage-and-changelog-plan.md)). 7 changes, newest first. **Silent** means that the vendor's notes don't mention it (0 of them).

The App is the ARM firmware with the menus, Modbus and battery protocols. The DSP controls the power. Their version numbers are separate, in hexadecimal. *Emulated*: the factory code was run. *Static*: it was read. *Inferred*: a conclusion. Nothing here was tried on a real inverter.

## App 11 (from 10)

- **Grid:** The "Export PV only" setting (HR 179 b3) now works and survives a restart. In a forced discharge window the App passes it to the DSP and asks for 100 % discharge power in place of HR 82, even with the forced discharge switch off. Below the stop limit (HR 83) only the window flag is sent. *Before:* The setting could be written, but the App never used it, and every start cleared it. *Who:* Owners who set it together with forced discharge windows (HR 84-89 or the half-hour marks). (HR 179 b3, HR 82, HR 83-89, HR 21 b10; emulated)
- **Grid:** Forced discharge and "charge last" now also work while AC couple and export are both on. *Before:* With HR 179 b11, HR 21 b15 and HR 103 above 0 all set, both were ignored. *Who:* Owners with an AC-coupled inverter who export and use either setting. (HR 179 b11, HR 21 b10, b15, HR 103, HR 110 b4, HR 84-89; emulated)
- **Battery:** A request to charge the battery first now holds off forced discharge. That is "charge first" while the battery is below its stop limit (HR 75), or a battery 10 points or more under HR 105, even with charge first off. *Before:* The App asked the DSP for both at once. *Who:* Owners whose charge first and forced discharge windows overlap, or whose battery is very low in a forced discharge window. (HR 21 b10, b11, HR 75, HR 84-89, HR 105; emulated)
- **Battery:** Lithium brand 17 now works over CAN: limits, voltage, current, SOC, state of health, cell values and alarms. The capacity is given as 64 Ah per pack. IR 90 (permits) and IR 96 (pack count) stay 0 for it; the pack count is in IR 95. *Before:* Brand 17 could be chosen, but nothing read its messages, and the battery communication warning came up. *Who:* Installers who choose brand 17 on CAN, and Modbus clients that read the battery registers. (HR 0 b10-14, IR 4-5, IR 81-83, IR 90-97, IR 98-104; emulated)
- **Modbus:** The battery capacity (IR 97) of lithium brands 2 and 8 on CAN is the one that the battery reports. A brand 8 battery that never sends it reads 0; brand 2 falls back to 50 Ah per pack. *Before:* Always 50 Ah per pack. *Who:* Modbus clients that read IR 97. (IR 97, HR 0 b10-14; emulated)
- **Grid:** With grid peak shaving on, the App no longer tells the DSP that the time window is active, nor the shaving level. The request itself is still sent. Two of the freed bits now carry "Export PV only". *Before:* Both went to the DSP. *Who:* Not known. An App and a DSP from different sides of this step could misread these bits. (HR 179 b7; emulated)
- **Other:** The App reports version 11. *Before:* 10. *Who:* Anyone who reads the version. (HR 9 b8-15; emulated)
