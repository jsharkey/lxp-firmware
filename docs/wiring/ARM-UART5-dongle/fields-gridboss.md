# GridBOSS register fields

**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py) from the
`## GridBOSS` section of every register file that has one. Do not edit by hand; edit the
owning file (last column) and regenerate.

⚠️ **Separate from [`fields.md`](fields.md) on purpose.** Many numbers mean something else on a
GridBOSS, so never apply an inverter's field to it, or the reverse. Firmware:
`IAAB-16xx_20250925_APP_preENC` ([`docs/58`](../../58-gridboss-iaab.md)). Ratings follow
[`provenance.md`](provenance.md); `n/a (inherited)` means the register is served but does
nothing on this device.

**Coverage:** 3 of the 591 served registers are documented here.
Not covered yet:

- **IR:** 0-42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68-69, 72-73, 76-77, 80-81, 84-85, 88-89, 92-93, 96-97, 100-101, 104-105, 108-109, 112-113, 116-117, 120-130, 500-519, 555-593, 595, 597-599
- **HR:** 0-8, 10, 12-19, 21-136, 144, 158-160, 169-170, 176-177, 179-198, 201-322, 2000-2001, 2003-2107, 4097-4137, 4500

| reg | field | name | unit | scale | decimals | traced | confidence | range (default) | metadata source | file |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 131 | SmartPortMode_input | Smart port modes (read-only copy) | bits | 1 | 0 | no | medium | read-only | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 0-1 | SmartPort1Mode | Smart port 1 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 2-3 | SmartPort2Mode | Smart port 2 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 4-5 | SmartPort3Mode | Smart port 3 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 20 bits 6-7 | SmartPort4Mode | Smart port 4 mode (0 unused, 1 smart load, 2 AC couple) | enum | 1 | 0 | no | medium | 0-2 (0); write also takes 3 | firmware trace | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | bits | 1 | 0 | no | medium | as HR 20 | black-box test | [GB-HR020-SmartPortMode](GB-HR020-SmartPortMode.md) |
